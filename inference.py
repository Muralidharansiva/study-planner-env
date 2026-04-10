import asyncio
import json
from typing import List

from my_env_v4.env import MyEnvV4Env, MyEnvV4Action

TASK_NAME = "study_planner"
BENCHMARK = "my_env_v4"
MODEL_NAME = "rule-based"

MAX_STEPS = 8
SUCCESS_THRESHOLD = 0.1

MAX_TOTAL_REWARD = MAX_STEPS * 1.0


def log_start():
    print(f"[START] task={TASK_NAME} env={BENCHMARK} model={MODEL_NAME}", flush=True)


def log_step(step, action, reward, done):
    print(
        f"[STEP] step={step} action={action} reward={reward:.2f} done={str(done).lower()} error=null",
        flush=True,
    )


def log_end(success, steps, score, rewards: List[float]):
    rewards_str = ",".join(f"{r:.2f}" for r in rewards)
    print(
        f"[END] success={str(success).lower()} steps={steps} score={score:.3f} rewards={rewards_str}",
        flush=True,
    )


def planner(obs):
    subjects = obs.subjects
    exams = obs.upcoming_exam_days
    hours = obs.available_hours

    priority = sorted(
        subjects.items(),
        key=lambda x: (x[1]["progress"], exams[x[0]])
    )

    plan = {}
    remaining = hours

    for s, data in priority:
        if remaining <= 0:
            break
        h = 2 if data["progress"] < 0.3 else 1
        h = min(h, remaining)
        plan[s] = h
        remaining -= h

    return json.dumps(plan)


async def main():
    env = await MyEnvV4Env.from_docker_image()

    rewards = []
    steps_taken = 0

    log_start()

    try:
        result = await env.reset()

        for step in range(1, MAX_STEPS + 1):
            if result.done:
                break

            action = planner(result.observation)

            result = await env.step(MyEnvV4Action(action))

            reward = result.reward or 0.0
            rewards.append(reward)
            steps_taken = step

            log_step(step, action, reward, result.done)

            if result.done:
                break

        score = sum(rewards) / MAX_TOTAL_REWARD
        score = max(0.0, min(1.0, score))
        success = score >= SUCCESS_THRESHOLD

    finally:
        await env.close()
        log_end(success, steps_taken, score, rewards)


if __name__ == "__main__":
    asyncio.run(main())