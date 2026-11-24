variable "docker_host" {
  description = "Docker daemon address. Empty = provider default. Windows: npipe:////./pipe/docker_engine"
  type        = string
  default     = ""
}

variable "environment" {
  description = "Environment name (dev, qa, prod)"
  type        = string
  default     = "dev"
  validation {
    condition     = contains(["dev", "qa"], var.environment)
    error_message = "This IaC lab only provisions dev or qa (prod needs SECRET_KEY handling)."
  }
}

variable "image_tag" {
  description = "Tag of the locally built devops-poc-app image"
  type        = string
  default     = "1.0.0"
}

variable "replicas" {
  description = "Number of containers"
  type        = number
  default     = 2
}

variable "base_port" {
  description = "First host port; replica N listens on base_port + N - 1"
  type        = number
  default     = 9101
}

variable "log_level" {
  type    = string
  default = "INFO"
}
