#!/bin/bash

# Azure Deployment Script for BloodChain AI

echo "🚀 Starting BloodChain AI Azure Deployment..."

# Login to Azure
az login

# Set variables
RESOURCE_GROUP="BloodChainAI-RG"
LOCATION="East US"
APP_NAME="bloodchain-ai-app"
PLAN_NAME="BloodChainAI-Plan"

# Create resource group
echo "📦 Creating resource group..."
az group create --name $RESOURCE_GROUP --location $LOCATION

# Create app service plan
echo "🏗️ Creating app service plan..."
az appservice plan create \
    --name $PLAN_NAME \
    --resource-group $RESOURCE_GROUP \
    --sku B1 \
    --is-linux

# Create web app
echo "🌐 Creating web app..."
az webapp create \
    --name $APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --plan $PLAN_NAME \
    --runtime "PYTHON|3.9"

# Configure app settings
echo "⚙️ Configuring app settings..."
az webapp config appsettings set \
    --resource-group $RESOURCE_GROUP \
    --name $APP_NAME \
    --settings \
    WEBSITES_PORT=5000 \
    FLASK_ENV=production \
    FLASK_DEBUG=0

# Deploy application
echo "📤 Deploying application..."
az webapp up \
    --name $APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --runtime "PYTHON|3.9" \
    --sku B1

echo "✅ Deployment complete!"
echo "🌐 Your app is available at: https://$APP_NAME.azurewebsites.net"
