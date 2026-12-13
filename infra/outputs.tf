output "resource_group_name" {
  value = azurerm_resource_group.this.name
}

output "acr_login_server" {
  value = azurerm_container_registry.this.login_server
}

output "container_app_name" {
  value = azurerm_container_app.this.name
}

output "app_url" {
  value = "https://${azurerm_container_app.this.ingress[0].fqdn}"
}
