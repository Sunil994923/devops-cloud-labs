output "urls" {
  description = "URLs of the provisioned containers"
  value       = [for c in docker_container.app : "http://localhost:${c.ports[0].external}"]
}

output "network" {
  value = docker_network.app.name
}
