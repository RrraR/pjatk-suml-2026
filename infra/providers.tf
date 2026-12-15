terraform {
  required_version = ">= 1.6.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }

  backend "azurerm" {
    resource_group_name  = "rg-suml-tfstate"
    storage_account_name = "stsumltfstates30137"
    container_name       = "tfstate"
    key                  = "ticket-triage.tfstate"
  }
}

provider "azurerm" {
  features {}
}
