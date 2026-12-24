resource "docker_network" "project" {
  name = var.network_name
}

resource "docker_volume" "notify_data" {
  name = "ri-tf-notify-data"
}

resource "docker_container" "notify" {
  name  = "ri-tf-notify"
  image = var.notify_image

  env = [
    "NOTIFICATION_STORAGE_MODE=normal",
    "NOTIFICATION_DATA_DIR=/app/var",
  ]

  ports {
    internal = 8001
    external = 18091
    ip       = "127.0.0.1"
  }

  networks_advanced {
    name = docker_network.project.name
  }

  volumes {
    volume_name    = docker_volume.notify_data.name
    container_path = "/app/var"
  }
}
