import asyncio
import os
import json
from typing import List

from my_env_v4.env import MyEnvV4Action, MyEnvV4Env

TASK_NAME = "study_planner"
BENCHMARK = "my_env_v4"

MAX_STEPS = 8
SUCCESS_SCORE_THRESHOLD = 0.1

_MAX_REWARD_PER_STEP = 15
MAX_TOTAL_REWARD = MAX_STEPS * _MAX_REWARD_PER_STEP


def log_start(task, env, model):
    print(f"[START] task={task} env={env} model={model}", flush=True)


def log_step(step, action, reward, done, error):
    print(
        f"[STEP] step={step} action={action} reward={reward:.2f} done={str(done).lower()} error={error or 'null'}",
        flush=True,
    )


def log_end(success, steps, score, rewards):
    rewards_str = ",".join(f"{r:.2f}" for r in rewards)
    print(f"[END] success={str(success).lower()} steps={steps} score={score:.3f} rewards={rewards_str}", flush=True)


def smart_planner(observation):
    subjects = observation.subjects
    available_hours = observation.available_hours
    exams = observation.upcoming_exam_days

    priority = []

    for subject, data in subjects.items():
        score = (
            (1 - data["progress"]) * 0.5 +
            (1 / (exams[subject] + 1)) * 0.3 +
            data["difficulty"] * 0.2
        )
        priority.append((subject, score))

    priority.sort(key=lambda x: x[1], reverse=True)

    plan = {}
    remaining = available_hours

    for subject, _ in priority:
        if remaining <= 0:
            break

        progress = subjects[subject]["progress"]

        hours = 2 if progress < 0.3 else 1
        if exams[subject] <= 2:
            hours += 1

        hours = min(hours, remaining)
        plan[subject] = hours
        remaining -= hours

    return json.dumps(plan)


async def main():
    env = await MyEnvV4Env.from_docker_image()

    rewards: List[float] = []
    steps_taken = 0

    log_start(TASK_NAME, BENCHMARK, "rule-based-agent")

    result = await env.reset()
    obs = result.observation

    for step in range(1, MAX_STEPS + 1):
        if result.done:
            break

        action = smart_planner(obs)

        result = await env.step(MyEnvV4Action(action))
        obs = result.observation

        reward = result.reward or 0.0
        rewards.append(reward)
        steps_taken = step

        log_step(step, action, reward, result.done, None)

    score = sum(rewards) / MAX_TOTAL_REWARD
    score = min(max(score, 0.0), 1.0)
    success = score >= SUCCESS_SCORE_THRESHOLD

    await env.close()
    log_end(success, steps_taken, score, rewards)


if __name__ == "__main__":
    asyncio.run(main())