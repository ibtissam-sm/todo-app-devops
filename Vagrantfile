# -*- mode: ruby -*-
# vi: set ft=ruby :
#
# Provisionne 2 VM locales :
#   - jenkins-vm : serveur Jenkins (CI/CD)
#   - k8s-vm     : cluster Kubernetes (Minikube)
# La configuration logicielle est déléguée à Ansible (ansible/playbook.yml)

Vagrant.configure("2") do |config|
  config.vm.box = "ubuntu/jammy64"

  # ---------- VM Jenkins ----------
  config.vm.define "jenkins-vm" do |jenkins|
    jenkins.vm.hostname = "jenkins-vm"
    jenkins.vm.network "private_network", ip: "192.168.56.10"
    jenkins.vm.provider "virtualbox" do |vb|
      vb.name = "jenkins-vm"
      vb.memory = 2048
      vb.cpus = 2
    end
  end

  # ---------- VM Kubernetes ----------
  config.vm.define "k8s-vm" do |k8s|
    k8s.vm.hostname = "k8s-vm"
    k8s.vm.network "private_network", ip: "192.168.56.11"
    k8s.vm.provider "virtualbox" do |vb|
      vb.name = "k8s-vm"
      vb.memory = 4096
      vb.cpus = 2
    end

    # Lance Ansible une fois les 2 VM démarrées
    k8s.vm.provision "ansible" do |ansible|
      ansible.playbook = "ansible/playbook.yml"
      ansible.inventory_path = "ansible/inventory.ini"
      ansible.limit = "all"
    end
  end
end
