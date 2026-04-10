import json
from typing import Dict
from my_env_v4.models import StudyObservation


class MyEnvV4Env:

    def __init__(self):
        self.day = 1
        self.available_hours = 4
        self.subjects = {}
        self.upcoming_exam_days = {}
        self.done = False

    @classmethod
    async def from_docker_image(cls, image_name=None):
        return cls()

    async def reset(self):
        self.day = 1
        self.done = False

        self.subjects = {
            "Math": {"difficulty": 0.8, "progress": 0.2},
            "Physics": {"difficulty": 0.6, "progress": 0.3},
            "Chemistry": {"difficulty": 0.7, "progress": 0.1},
        }

        self.upcoming_exam_days = {
            "Math": 5,
            "Physics": 7,
            "Chemistry": 6,
        }

        return self._result(0.0)

    async def step(self, action):
        if self.done:
            return self._result(0.0)

        plan = action.message if hasattr(action, "message") else {}

        reward = 0.0
        total_hours = sum(plan.values()) if isinstance(plan, dict) else 0

        # Penalty: overload
        if total_hours > self.available_hours:
            reward -= 0.3

        # Progress update
        for subject, hours in plan.items():
            if subject in self.subjects:
                difficulty = self.subjects[subject]["difficulty"]
                gain = hours * (1 - difficulty) * 0.2
                self.subjects[subject]["progress"] += gain
                reward += gain

        # Weak subject bonus
        weakest = min(self.subjects.items(), key=lambda x: x[1]["progress"])[0]
        if weakest in plan:
            reward += 0.4

        # Exam urgency penalty
        for subject, days in self.upcoming_exam_days.items():
            if days <= 2 and subject not in plan:
                reward -= 0.4

        # Normalize
        reward = max(0.0, min(1.0, reward))

        self.day += 1
        if self.day > 7:
            self.done = True

        return self._result(reward)

    def state(self):
        return {
            "day": self.day,
            "subjects": self.subjects
        }

    def _result(self, reward):
        class Result:
            def __init__(self, obs, reward, done):
                self.observation = obs
                self.reward = reward
                self.done = done

        obs = StudyObservation(
            day=self.day,
            subjects=self.subjects,
            available_hours=self.available_hours,
            upcoming_exam_days=self.upcoming_exam_days,
        )

        return Result(obs, reward, self.done)

    async def close(self):
        pass


class MyEnvV4Action:
    def __init__(self, message):
        self.message = self._parse(message)

    def _parse(self, msg):
        try:
            return json.loads(msg)
        except:
            return {}