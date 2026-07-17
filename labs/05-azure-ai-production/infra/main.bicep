targetScope = 'resourceGroup'

@description('Short workload name used to derive globally unique resource names.')
@minLength(3)
@maxLength(20)
param workloadName string = 'ai-production-lab'

@description('Deployment environment label.')
@allowed([
  'dev'
  'test'
  'prod'
])
param environmentName string = 'dev'

@description('Azure region. Confirm that the chosen model is available here before deployment.')
param location string = resourceGroup().location

@description('Immutable OCI image reference, preferably pinned by digest.')
param containerImage string

@description('Azure OpenAI model name available in the selected region.')
param modelName string

@description('Azure OpenAI model version from the current model catalog.')
param modelVersion string

@description('Stable application-facing deployment name.')
param modelDeploymentName string = 'chat-model'

@description('Provisioned model capacity in thousands of tokens per minute.')
@minValue(1)
param modelCapacity int = 10

@description('Minimum Container Apps replicas. Keep at least one for predictable readiness.')
@minValue(0)
param minReplicas int = 1

@description('Maximum Container Apps replicas.')
@minValue(1)
param maxReplicas int = 3

var suffix = uniqueString(subscription().id, resourceGroup().id, workloadName, environmentName)
var resourcePrefix = '${workloadName}-${environmentName}'
var logAnalyticsName = take('log-${resourcePrefix}-${suffix}', 63)
var containerEnvironmentName = take('cae-${resourcePrefix}-${suffix}', 60)
var containerAppName = take('ca-${resourcePrefix}-${suffix}', 32)
var identityName = take('id-${resourcePrefix}-${suffix}', 128)
var openAiName = take('oai-${resourcePrefix}-${suffix}', 64)
var openAiUserRoleId = '5e0bd9bd-7b93-4f28-af87-19fc36ad61bd'

resource logs 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: logAnalyticsName
  location: location
  properties: {
    retentionInDays: 30
    features: {
      enableLogAccessUsingOnlyResourcePermissions: true
    }
  }
}

resource containerEnvironment 'Microsoft.App/managedEnvironments@2025-01-01' = {
  name: containerEnvironmentName
  location: location
  properties: {
    appLogsConfiguration: {
      destination: 'log-analytics'
      logAnalyticsConfiguration: {
        customerId: logs.properties.customerId
        sharedKey: logs.listKeys().primarySharedKey
      }
    }
  }
}

resource workloadIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: identityName
  location: location
}

resource openAi 'Microsoft.CognitiveServices/accounts@2025-06-01' = {
  name: openAiName
  location: location
  kind: 'OpenAI'
  sku: {
    name: 'S0'
  }
  properties: {
    customSubDomainName: openAiName
    disableLocalAuth: true
    publicNetworkAccess: 'Enabled'
    dynamicThrottlingEnabled: true
  }
}

resource modelDeployment 'Microsoft.CognitiveServices/accounts/deployments@2025-06-01' = {
  parent: openAi
  name: modelDeploymentName
  sku: {
    name: 'Standard'
    capacity: modelCapacity
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: modelName
      version: modelVersion
    }
    raiPolicyName: 'Microsoft.DefaultV2'
    versionUpgradeOption: 'OnceNewDefaultVersionAvailable'
  }
}

resource openAiRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(openAi.id, workloadIdentity.id, openAiUserRoleId)
  scope: openAi
  properties: {
    principalId: workloadIdentity.properties.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId(
      'Microsoft.Authorization/roleDefinitions',
      openAiUserRoleId
    )
  }
}

resource app 'Microsoft.App/containerApps@2025-01-01' = {
  name: containerAppName
  location: location
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${workloadIdentity.id}': {}
    }
  }
  properties: {
    managedEnvironmentId: containerEnvironment.id
    configuration: {
      activeRevisionsMode: 'Single'
      ingress: {
        external: true
        allowInsecure: false
        targetPort: 8000
        transport: 'auto'
      }
    }
    template: {
      containers: [
        {
          name: 'api'
          image: containerImage
          env: [
            {
              name: 'SERVICE_NAME'
              value: workloadName
            }
            {
              name: 'APP_ENVIRONMENT'
              value: environmentName
            }
            {
              name: 'AI_PROVIDER'
              value: 'azure_openai'
            }
            {
              name: 'AZURE_AUTH_MODE'
              value: 'entra_id'
            }
            {
              name: 'AZURE_OPENAI_ENDPOINT'
              value: 'https://${openAi.name}.openai.azure.com'
            }
            {
              name: 'AZURE_OPENAI_DEPLOYMENT'
              value: modelDeploymentName
            }
            {
              name: 'AZURE_CLIENT_ID'
              value: workloadIdentity.properties.clientId
            }
          ]
          resources: {
            cpu: json('0.5')
            memory: '1Gi'
          }
          probes: [
            {
              type: 'Liveness'
              httpGet: {
                path: '/health/live'
                port: 8000
                scheme: 'HTTP'
              }
              initialDelaySeconds: 5
              periodSeconds: 10
              timeoutSeconds: 2
              failureThreshold: 3
            }
            {
              type: 'Readiness'
              httpGet: {
                path: '/health/ready'
                port: 8000
                scheme: 'HTTP'
              }
              initialDelaySeconds: 5
              periodSeconds: 10
              timeoutSeconds: 2
              failureThreshold: 3
            }
          ]
        }
      ]
      scale: {
        minReplicas: minReplicas
        maxReplicas: maxReplicas
        rules: [
          {
            name: 'http-concurrency'
            http: {
              metadata: {
                concurrentRequests: '50'
              }
            }
          }
        ]
      }
    }
  }
  dependsOn: [
    modelDeployment
    openAiRole
  ]
}

output containerAppName string = app.name
output containerAppUrl string = 'https://${app.properties.configuration.ingress.fqdn}'
output azureOpenAiEndpoint string = 'https://${openAi.name}.openai.azure.com'
output managedIdentityClientId string = workloadIdentity.properties.clientId
