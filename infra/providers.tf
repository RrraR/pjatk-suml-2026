terraform {
  required_version = ">= 1.6.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }

  # TODO: Uncomment after bootstrapping remote state Storage Account
  # backend "azurerm" {
  #   resource_group_name  = "rg-suml-tfstate"
  #   storage_account_name = "stsumltfstateXXXX"
  #   container_name       = "tfstate"
  #   key                  = "ticket-triage.tfstate"
  # }
}

provider "azurerm" {
  features {}
}
