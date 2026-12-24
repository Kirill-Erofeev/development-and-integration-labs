variable "network_name" {
  description = "Имя учебной сети Docker"
  type        = string
  default     = "ri-terraform-lab"
}

variable "notify_image" {
  description = "Полный локальный ID образа ri-notify:tf19"
  type        = string

  validation {
    condition     = can(regex("^sha256:[0-9a-f]{64}$", var.notify_image))
    error_message = "Укажите полный идентификатор sha256 из docker image inspect."
  }
}
