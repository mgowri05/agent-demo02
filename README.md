# Asato Template repository

This is a common template for all repositories created at Asato.

## Getting Started

After creating a new repository from this template, follow these steps to set up your project:

### 1. Update Configuration Files

Update the following files with your project-specific information:

- **Makefile**: Update project name, version, and other build configurations
- **Helm Chart Configuration**:
  - `helm/Chart.yaml`: Update chart name, version, and description
  - `helm/values.yaml`: Configure your application's default values
- **Development Container**:
  - `.dev.container/devcontainer.json`: Customize your development environment settings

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

## Need Help?

If you encounter any issues or need assistance, please reach out to the Asato DevOps team.
