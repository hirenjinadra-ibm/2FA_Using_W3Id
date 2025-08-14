This is sample demo app for w3 SSO OIDC integration with Gradio

The setup is not a typcial OIDC flow, rather it forces relogin after logout After install the requrired libs, one needs to drop a .env file with content like below:

IBM_CLIENT_ID = "the oidc client id" IBM_CLIENT_SECRET = "the oidc client secret" SECRET_KEY = "your_secret_key_here" # Replace with a strong secret for production, e.g., using secrets.token_hex(32) IBM_W3_OAUTH_METADATA_URL = 'metada url from the sso configuration' GROUP_NAME = "the controlling bluegropu name"