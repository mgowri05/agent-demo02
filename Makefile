TOPDIR := $(shell git rev-parse --show-toplevel)
TOOLCHAIN_DIR := $(TOPDIR)/toolchain

## APP_NAME is mandatory
APP_NAME := 

# Set the directory where the Dockerfile is located
# DOCKER_DIR defaults to $(TOPDIR)
#DOCKER_DIR := $(TOPDIR)/transform

## For Data Product, the manifest and dataProductTemplate 
## files are mandatory. These are not needed for other types
## of applications.
#MANIFEST_FILE := $(TOPDIR)/manifests/shadow_it_manifest.json
#DPT_FILE := $(TOPDIR)/helm/templates/dataProductTemplate.yaml

## Include this for Data Products only.
#include $(TOOLCHAIN_DIR)/make/dataproduct.mk

# include this for all other applications or if the default behaviour
# from dataproduct.mk is not desired.
#include $(TOOLCHAIN_DIR)/make/build.mk

## Use 'make help' to see the available targets.
### Only works if either dataproduct.mk or build.mk is included.






