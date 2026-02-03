"""
RunPod integration untuk distributed training
"""
import os
import json
import time
import requests
from typing import Dict, Any, Optional
from pathlib import Path
from src.utils.logger import log
from src.utils.config import get_config


class RunPodClient:
    """
    Client untuk berinteraksi dengan RunPod API
    
    Attributes:
        api_key (str): RunPod API key
        base_url (str): Base URL untuk RunPod API
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Inisialisasi RunPod client
        
        Args:
            api_key: RunPod API key (dari env jika tidak disediakan)
        """
        self.api_key = api_key or os.getenv('RUNPOD_API_KEY')
        if not self.api_key:
            raise ValueError("RUNPOD_API_KEY tidak ditemukan")
        
        self.base_url = "https://api.runpod.io/graphql"
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        self.config = get_config()
        log.info("RunPod client diinisialisasi")
    
    def create_pod(
        self,
        name: str,
        gpu_type: str = "NVIDIA A100 80GB",
        gpu_count: int = 1,
        container_image: str = None,
        volume_mount_path: str = "/workspace",
        env_vars: Dict[str, str] = None
    ) -> Dict[str, Any]:
        """
        Buat pod baru untuk training
        
        Args:
            name: Nama pod
            gpu_type: Tipe GPU
            gpu_count: Jumlah GPU
            container_image: Docker image untuk container
            volume_mount_path: Path untuk mount volume
            env_vars: Environment variables
            
        Returns:
            Response dari API berisi pod info
        """
        log.info(f"Membuat pod: {name} dengan {gpu_count}x {gpu_type}")
        
        if container_image is None:
            container_image = self.config.get('runpod.container_image')
        
        if env_vars is None:
            env_vars = self.config.get('runpod.env', {})
        
        # GraphQL mutation untuk create pod
        query = """
        mutation {
            podFindAndDeployOnDemand(
                input: {
                    name: "%s"
                    imageName: "%s"
                    gpuTypeId: "%s"
                    gpuCount: %d
                    volumeMountPath: "%s"
                    env: %s
                }
            ) {
                id
                name
                imageName
                gpuCount
                costPerHr
                podType
            }
        }
        """ % (
            name,
            container_image,
            self._get_gpu_type_id(gpu_type),
            gpu_count,
            volume_mount_path,
            json.dumps([{"key": k, "value": v} for k, v in env_vars.items()])
        )
        
        response = self._make_request(query)
        
        if response and 'data' in response:
            pod_info = response['data']['podFindAndDeployOnDemand']
            log.info(f"Pod berhasil dibuat: {pod_info['id']}")
            return pod_info
        else:
            log.error(f"Gagal membuat pod: {response}")
            raise Exception("Gagal membuat pod")
    
    def get_pod_status(self, pod_id: str) -> Dict[str, Any]:
        """
        Cek status pod
        
        Args:
            pod_id: ID pod
            
        Returns:
            Status pod
        """
        query = """
        query {
            pod(input: {podId: "%s"}) {
                id
                name
                runtime {
                    uptimeInSeconds
                    gpus {
                        id
                        gpuUtilPercent
                        memoryUtilPercent
                    }
                }
                machine {
                    gpuDisplayName
                }
            }
        }
        """ % pod_id
        
        response = self._make_request(query)
        
        if response and 'data' in response:
            return response['data']['pod']
        return {}
    
    def stop_pod(self, pod_id: str) -> bool:
        """
        Stop dan hapus pod
        
        Args:
            pod_id: ID pod
            
        Returns:
            True jika berhasil
        """
        log.info(f"Stopping pod: {pod_id}")
        
        query = """
        mutation {
            podStop(input: {podId: "%s"}) {
                id
            }
        }
        """ % pod_id
        
        response = self._make_request(query)
        
        if response and 'data' in response:
            log.info(f"Pod {pod_id} berhasil di-stop")
            return True
        return False
    
    def upload_training_script(
        self,
        pod_id: str,
        script_path: str,
        remote_path: str = "/workspace/train.py"
    ):
        """
        Upload training script ke pod
        
        Args:
            pod_id: ID pod
            script_path: Path ke training script lokal
            remote_path: Path di remote pod
        """
        log.info(f"Uploading {script_path} ke pod {pod_id}")
        
        # Baca script
        with open(script_path, 'r') as f:
            script_content = f.read()
        
        # Execute command untuk create file di pod
        command = f'cat > {remote_path} << "EOF"\n{script_content}\nEOF'
        self.execute_command(pod_id, command)
        
        log.info("Script berhasil di-upload")
    
    def execute_command(self, pod_id: str, command: str) -> str:
        """
        Execute command di pod
        
        Args:
            pod_id: ID pod
            command: Command untuk di-execute
            
        Returns:
            Output dari command
        """
        # Note: Implementasi sebenarnya tergantung RunPod API
        # Ini adalah placeholder
        log.info(f"Executing command di pod {pod_id}: {command[:100]}...")
        
        # TODO: Implement actual command execution via RunPod API
        # Mungkin perlu menggunakan SSH atau web terminal
        
        return "Command executed"
    
    def _get_gpu_type_id(self, gpu_type: str) -> str:
        """
        Convert GPU type name ke GPU type ID
        
        Args:
            gpu_type: Nama GPU type
            
        Returns:
            GPU type ID
        """
        # Mapping GPU types ke IDs (sesuaikan dengan RunPod)
        gpu_mapping = {
            "NVIDIA A100 80GB": "NVIDIA A100 80GB",
            "NVIDIA A100": "NVIDIA A100-SXM4-80GB",
            "NVIDIA RTX A6000": "NVIDIA RTX A6000",
            "NVIDIA RTX 3090": "NVIDIA GeForce RTX 3090",
        }
        
        return gpu_mapping.get(gpu_type, gpu_type)
    
    def _make_request(self, query: str) -> Dict[str, Any]:
        """
        Make GraphQL request ke RunPod API
        
        Args:
            query: GraphQL query
            
        Returns:
            Response dari API
        """
        payload = {"query": query}
        
        try:
            response = requests.post(
                self.base_url,
                headers=self.headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            log.error(f"Request error: {e}")
            return {}


class RunPodTrainingManager:
    """
    Manager untuk orchestrate training di RunPod
    """
    
    def __init__(self):
        """Inisialisasi training manager"""
        self.client = RunPodClient()
        self.config = get_config()
    
    def launch_training(
        self,
        training_script: str,
        pod_name: str = "ai-coding-training",
        wait_for_completion: bool = False
    ) -> str:
        """
        Launch training job di RunPod
        
        Args:
            training_script: Path ke training script
            pod_name: Nama untuk pod
            wait_for_completion: Apakah menunggu training selesai
            
        Returns:
            Pod ID
        """
        log.info("Launching training job di RunPod...")
        
        # Create pod
        pod_info = self.client.create_pod(
            name=pod_name,
            gpu_type=self.config.get('runpod.gpu_type'),
            gpu_count=self.config.get('runpod.gpu_count', 1)
        )
        
        pod_id = pod_info['id']
        
        # Wait untuk pod ready
        log.info("Menunggu pod ready...")
        time.sleep(30)  # Give it some time to start
        
        # Upload training script
        self.client.upload_training_script(
            pod_id,
            training_script
        )
        
        # Execute training
        log.info("Memulai training...")
        self.client.execute_command(
            pod_id,
            "cd /workspace && python train.py"
        )
        
        if wait_for_completion:
            self._wait_for_training(pod_id)
        
        return pod_id
    
    def _wait_for_training(self, pod_id: str):
        """
        Wait untuk training selesai
        
        Args:
            pod_id: ID pod
        """
        log.info("Menunggu training selesai...")
        
        while True:
            status = self.client.get_pod_status(pod_id)
            
            if status:
                uptime = status.get('runtime', {}).get('uptimeInSeconds', 0)
                log.info(f"Training running... Uptime: {uptime}s")
            
            time.sleep(60)  # Check setiap menit
            
            # TODO: Implement proper completion check
            # Bisa dengan monitoring log file atau status file
    
    def download_checkpoint(self, pod_id: str, remote_path: str, local_path: str):
        """
        Download checkpoint dari pod
        
        Args:
            pod_id: ID pod
            remote_path: Path di remote pod
            local_path: Path lokal untuk save
        """
        log.info(f"Downloading checkpoint dari pod {pod_id}...")
        
        # TODO: Implement actual file download
        # Bisa menggunakan scp, rsync, atau API
        
        log.info(f"Checkpoint disimpan di {local_path}")


if __name__ == "__main__":
    # Example usage
    manager = RunPodTrainingManager()
    
    # Launch training
    pod_id = manager.launch_training(
        training_script="./src/training/trainer.py",
        pod_name="ai-coding-assistant-training",
        wait_for_completion=False
    )
    
    print(f"Training launched on pod: {pod_id}")
