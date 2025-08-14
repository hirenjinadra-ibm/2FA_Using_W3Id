import os
import uvicorn
import gradio as gr

from authlib.integrations.starlette_client import OAuth, OAuthError
from fastapi import FastAPI, Depends, Request
from starlette.config import Config
from starlette.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from bluegroup_checker import in_group_check
from dotenv import load_dotenv

# OAuth settings
load_dotenv()
IBM_CLIENT_ID = os.getenv("IBM_CLIENT_ID")
IBM_CLIENT_SECRET = os.getenv("IBM_CLIENT_SECRET")
IBM_W3_OAUTH_METADATA_URL = os.getenv("IBM_W3_OAUTH_METADATA_URL")
SECRET_KEY =  os.getenv("SECRET_KEY") # for session encryption

# Set up OAuth
config_data = {'IBM_CLIENT_ID': IBM_CLIENT_ID, 'IBM_CLIENT_SECRET': IBM_CLIENT_SECRET}
starlette_config = Config(environ=config_data)
oauth = OAuth(starlette_config)
oauth.register(
    name='ibm',
    server_metadata_url=IBM_W3_OAUTH_METADATA_URL,
    client_kwargs={'scope': 'openid email profile'},
    authorize_params={'prompt': 'login', 'max_age': 0}
)
app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)

# Dependency to get the current user
def get_user(request: Request):
    user = request.session.get('user')
    if user:
        # modify to return username or email as needed
        return user['name']
    return None

@app.get('/')
def public(user: dict = Depends(get_user)):
    if user:
        return RedirectResponse(url='/gradio')
    else:
        return RedirectResponse(url='/login-demo')

@app.route('/logout')
async def logout(request: Request):
    request.session.pop('user', None)
    return RedirectResponse(url='/')

@app.route('/login')
async def login(request: Request):
    redirect_uri = request.url_for('auth')
    response = await oauth.ibm.authorize_redirect(request, redirect_uri)
    return response

@app.get('/not_authorized')
def not_authorized():
    return "You are not authorized to access this application."

@app.route('/auth')
async def auth(request: Request):
    try:
        access_token = await oauth.ibm.authorize_access_token(request) 
        # check user blue group here
        email = dict(access_token)["userinfo"]["email"]
        if not in_group_check(email):
            print(f"User email: {email} group check failed.") #todo change to logger
            return RedirectResponse(url='/not_authorized')
        print(f"User email: {email} group check successful.") #todo change to logger
    except OAuthError:
        return RedirectResponse(url='/')
    request.session['user'] = dict(access_token)["userinfo"]
    return RedirectResponse(url='/')

@app.middleware("http")
async def postprocess_middleware(request, call_next):
    ''' Middleware to redirect to login if 401 response '''
    response = await call_next(request)
    return RedirectResponse("/login") if response.status_code == 401 else response

with gr.Blocks() as login_demo:
    gr.Button("Login", link="/login")

app = gr.mount_gradio_app(app, login_demo, path="/login-demo")

def greet(request: gr.Request):
    return f"Welcome to Gradio, {request.username}"

with gr.Blocks() as main_demo:
    m = gr.Markdown("Welcome to Gradio!")
    gr.Button("Logout", link="/logout")
    main_demo.load(greet, None, m)

app = gr.mount_gradio_app(app, main_demo, path="/gradio", auth_dependency=get_user)


if __name__ == '__main__':
    uvicorn.run(app)