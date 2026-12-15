variable "project_name" {
  description = "Base name for resources (lowercase alphanumeric)"
  type        = string
  default     = "tickettriages30137"
}

variable "location" {
  description = "Azure region"
  type        = string
  default     = "polandcentral"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "prod"
}

variable "container_image" {
  description = "Container image tag deployed to Container Apps (bootstrap placeholder before first CI push)"
  type        = string
  default     = "mcr.microsoft.com/azuredocs/containerapps-helloworld:latest"
}
