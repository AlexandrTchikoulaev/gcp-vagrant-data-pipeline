Vagrant.configure("2") do |config|
  
  # --- DADOS DO TEU NOVO PROJETO ---
  GOOGLE_PROJECT_ID = "adpd-project"
  GOOGLE_EMAIL = "vagrant-admin@adpd-project.iam.gserviceaccount.com"
  # ---------------------------------
  
  GOOGLE_BUCKET_NAME = "adpd-dados-2025-novo"
  GOOGLE_JSON_KEY = "/app/gcp-key.json"
  SSH_PRIVATE_KEY = "/app/gcp_key"
  GCP_USER = "vagrant"

  config.vm.box = "google/gce"

  config.vm.provider :google do |google, override|
    google.google_project_id = GOOGLE_PROJECT_ID
    google.google_json_key_location = GOOGLE_JSON_KEY
    google.service_account = GOOGLE_EMAIL

    google.scopes = ['https://www.googleapis.com/auth/cloud-platform']
    google.image_family = 'ubuntu-2404-lts-amd64'
    google.image_project_id = 'ubuntu-os-cloud' # Corrige o erro da imagem
    google.machine_type = 'e2-micro'
    google.zone = 'us-central1-a'
    google.disk_size = 30
    google.preemptible = true
    google.auto_restart = false
    google.on_host_maintenance = "TERMINATE"
    
    # Injeta a chave automaticamente na Google Cloud
    if File.exist?("gcp_key.pub")
      pub_key = File.read("gcp_key.pub").strip
      google.metadata = { 'ssh-keys' => "#{GCP_USER}:#{pub_key}" }
    end

    override.ssh.username = GCP_USER
    override.ssh.private_key_path = SSH_PRIVATE_KEY
  end

  config.vm.synced_folder ".", "/vagrant", disabled: true

  config.vm.provision "file", source: "./src", destination: "$HOME/src"
  config.vm.provision "file", source: "./bootstrap.sh", destination: "$HOME/bootstrap.sh"
  config.vm.provision "file", source: "./requirements.txt", destination: "$HOME/requirements.txt"

  config.vm.provision "shell", privileged: false , inline: "chmod +x $HOME/bootstrap.sh && $HOME/bootstrap.sh #{GOOGLE_BUCKET_NAME}"
end