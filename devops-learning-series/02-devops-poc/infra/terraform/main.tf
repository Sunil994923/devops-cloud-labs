# =============================================================================
# Infrastructure as Code (IaC) with Terraform - 100% local and free.
# The "infrastructure" here is a Docker network + container, managed through the
# Docker provider. The workflow (init -> plan -> apply -> destroy, state, drift)
# is IDENTICAL to managing AWS/Azure/GCP resources - without any cloud cost.
# =============================================================================

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {
  # Empty = provider default (unix socket on Linux/macOS).
  # Windows Docker Desktop: set docker_host = "npipe:////./pipe/docker_engine" in terraform.tfvars
  host = var.docker_host != "" ? var.docker_host : null
}

resource "docker_network" "app" {
  name = "devops-iac-${var.environment}"
}

# References an image already built locally by scripts/build.sh
resource "docker_image" "app" {
  name         = "devops-poc-app:${var.image_tag}"
  keep_locally = true # don't delete the image on `terraform destroy`
}

resource "docker_container" "app" {
  count = var.replicas
  name  = "devops-iac-${var.environment}-${count.index + 1}"
  image = docker_image.app.image_id

  env = [
    "APP_ENV=${var.environment}",
    "APP_VERSION=${var.image_tag}",
    "LOG_LEVEL=${var.log_level}",
  ]

  ports {
    internal = 5000
    external = var.base_port + count.index
  }

  networks_advanced {
    name = docker_network.app.name
  }

  healthcheck {
    test = ["CMD", "python", "-c",
    "import urllib.request as u; u.urlopen('http://127.0.0.1:5000/health', timeout=2)"]
    interval = "15s"
    timeout  = "3s"
    retries  = 3
    # must match the image HEALTHCHECK, otherwise every plan shows a change (drift)
    start_period = "5s"
  }

  restart = "unless-stopped"
}
