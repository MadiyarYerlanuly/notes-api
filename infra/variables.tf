variable "image" {
  description = "The container image of the notes-api service tagged with a full commit SHA"
  type        = string
  default     = "ghcr.io/madiyaryerlanuly/notes-api:ae4dda36833859dc7d80cbfee8fe7e227abadcd4"
}

variable "internal_port" {
  description = "The port my service listens on inside the container - the contract's PORT"
  type        = number
  default     = 8080
}

variable "host_port" {
  description = "The port on my laptop: http://localhost:<host_port>/healthz"
  type        = number
  default     = 8080
}

variable "restart_policy" {
  description = "What Docker does when my service exits: no, on-failure, always or unless-stopped"
  type        = string
  default     = "no"
}
