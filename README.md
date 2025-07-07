# Boilerplate for creating AI Agents

## Overview

The agent-svc is sample agent which is based on [agent-asato](https://github.com/AsatoCorp/agent-asato) agent asato framework.
The agent-svc is a template to build new agents. This agent-svc includes all basic scaffolding needed to get started. As an agent developer, you will create new agent repo using this agent-svc template. You will generally update following files. (Note: you may have custom logic too)

  - ./helm/values.yaml ( especially agentConfig section )
  - Chart.yaml to update name and version

You can configure the agent to use mcp server and mcp tools (refer [mcp-asato-server](https://github.com/AsatoCorp/asato-api) repo) in the agent config. The agent config ( which is in ./helm/values.yaml ) is the main input configuration to the agent.

Based on the use case, you can add local tools in ./tools directory and reference them in routers/agents.py or scheduled_agents.py.

Agents will be deployed through custom resources by the platform operator.

Once you tested your changes locally or in devcontainer, commit your changes to main and create a v* tag. Then go to platform-gitops repo and create an argoCD application for your agent. This argoCD application will be deployed by platform-gitops pipeline.


This is a simple agent to use as reference for developers. This show cases a quick way to perform end to end tests with agent framework and mcp server. Idea is to share the boilerplate code to get started quickly.

## Getting Started

Crate the new repo using the agents-svc template ( when you create the new repo, select agent-template), follow below steps to set up your project:

### 1. Update Configuration Files

Update the following files with your project-specific information:

- **Makefile**: Update APP_NAME, VERSION_PREFIX
- **Helm Chart Configuration**:
  - `helm/Chart.yaml`: Update chart name, version, and description
  - `helm/values.yaml`: Configure your application's default values
  - `helm/templates/agentTemplate.yaml`: Review agentTemplate.yaml configururation. This file is rendered based on values.yaml. This is deployed if agent is tenant scoped
  - `helm/templates/agent.yaml`: Review agent.yaml configuration. This file is rendered based on values.yaml. This is deployed if agent is global scoped

- **Development Container**:
  - `.dev.container/devcontainer.json`: Customize your development environment settings

  For reference, refer helm/values.example file.
  For each agent, edit the agentConfig section based your use cases.
  Rest of the sections in the values.yaml are standard, needed for most agents.

### 2. Update Toolchain Submodule

The template includes a toolchain submodule that contains common development tools and configurations. To get the latest version:

```bash
# Initialize the submodule if not already done
git submodule init
git submodule update

# Update to the latest version
git submodule update --remote
```

### 3. Verify Setup

After updating all configurations:

1. Run `make help` to verify the Makefile is properly configured
2. Test the development container setup
3. Validate Helm chart configurations


### How to add local tools to the agent-svc code base
Assuming you will create a new local tools code and you place them in some directory, it could be in agents/tools directory too.
After that, you will import the tools into agents/routers/agents.py and add it to the below tools list like this

```
    tools = [add, multiply, divide, subtract, websearch]
```

When caller invokes the agents API, the agent will call your tools in addition to mcp tools you have mentioned in the agentConfig section in the helm/values.yaml. The minimal or no code changes needed    in the agent-svc template. You will edit the agent prompts in the ./helm/values.yaml.


### Environment Configuration
The application uses environment variables for configuration. When the agent is running on Kubernetes cluster, these envs are surfaced through the secret called asato-secret-<teannt-namespace>

```
  APP_ROLE_ID=""
  APP_SECRET_ID=""
  AZURE_OPENAI_API_KEY=""
  AZURE_OPENAI_API_VERSION=""
  AZURE_OPENAI_ENDPOINT=""
  AZURE_OPENAI_MODEL_NAME=""
  CLIENT_ID=""
  CLIENT_SECRET=""
  KEYCLOAK_AUTH_URL=""
  SENTRY_DSN=""
  TAVILY_API_KEY=""
  TENANT_ID=""
```


### Running the Application on devcontainer or minikube
- Note: The production deployment happens through platform-gitops operation.


- For local testing, you can use the devcontainer or minikube to test the agents. Use the `make` targets like below to deploy the agent
```
make helm
make deploy
```

TODO: Add more details on how to run and test on devcontainer/minikube. Talk about dependencies or pre-reqs
