from fastapi import FastAPI
from my_env_v4.env import MyEnvV4Env, MyEnvV4Action

app = FastAPI()
env = None


@app.on_event("startup")
async def startup():
    global env
    env = await MyEnvV4Env.from_docker_image()


@app.post("/reset")
async def reset():
    res = await env.reset()
    return {
        "observation": res.observation.dict(),
        "reward": res.reward,
        "done": res.done
    }


@app.post("/step")
async def step(action: dict):
    res = await env.step(MyEnvV4Action(message=str(action)))
    return {
        "observation": res.observation.dict(),
        "reward": res.reward,
        "done": res.done
    }