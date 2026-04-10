import json
from my_env_v4.models import StudyObservation


class MyEnvV4Env:

    def __init__(self):
        self.day = 1
        self.available_hours = 4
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

        self.exams = {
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
        total = sum(plan.values())

        if total > self.available_hours:
            reward -= 0.3

        for s, h in plan.items():
            if s in self.subjects:
                diff = self.subjects[s]["difficulty"]
                gain = h * (1 - diff) * 0.2
                self.subjects[s]["progress"] += gain
                reward += gain

        weakest = min(self.subjects, key=lambda x: self.subjects[x]["progress"])
        if weakest in plan:
            reward += 0.4

        for s, d in self.exams.items():
            if d <= 2 and s not in plan:
                reward -= 0.4

        reward = max(0.0, min(1.0, reward))

        self.day += 1
        if self.day > 7:
            self.done = True

        return self._result(reward)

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
            upcoming_exam_days=self.exams,
        )

        return Result(obs, reward, self.done)

    async def close(self):
        pass


class MyEnvV4Action:
    def __init__(self, message):
        try:
            self.message = json.loads(message)
        except:
            self.message = {}