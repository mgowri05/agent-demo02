## Testing notes


### Local mode: Start the api server

Set below Env's in your .env

```
SENTRY_DSN=""
TAVILY_API_KEY=""
AZURE_OPENAI_API_KEY=""
TOKEN=""
TENANT_ID="wellstreet"
AZURE_OPENAI_ENDPOINT="https://dataproduct-agents.openai.azure.com/"
AZURE_OPENAI_MODEL_NAME="gpt-4.1"
AZURE_OPENAI_API_VERSION="2025-01-01-preview"
```

Edit the examples/agent-example.yaml to have intended userPrompt and systemPromt
then export the agent config for server to read your local agent config. Else server reads from examples/agent-config.yaml.
Note: If agent is running on k8s, the configmap is mounted inside the pod at /config/agent.yaml

```
export AGENT_CONFIG_FILE = examples/agent-config.yaml

./bin/run dev
```

### Start the scheduled job API

```
curl -X POST -H "Content-Type: application/json" \
    -H "Authorization:Bearer $TOKEN"  localhost:8000/api/v1/start
```


For the actual deployment, this will be done by the CICD process
