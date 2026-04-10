from fastapi import FastAPI
from my_env_v4.env import MyEnvV4Env, MyEnvV4Action

app = FastAPI()

env = None

@app.on_event("startup")
async def startup():
    global env
    env = await MyEnvV4Env.from_docker_image()


@app.get("/")
def home():
    return {
        "status": "running",
        "message": "Study Planner OpenEnv is live"
    }


@app.post("/reset")
async def reset():
    result = await env.reset()

    return {
        "observation": result.observation.dict(),
        "reward": result.reward,
        "done": result.done
    }


@app.post("/step")
async def step(action: dict):
    # Convert dict → string → parsed inside Action
    result = await env.step(MyEnvV4Action(message=str(action)))

    return {
        "observation": result.observation.dict(),
        "reward": result.reward,
        "done": result.done
    }