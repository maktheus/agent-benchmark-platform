import docker
from typing import Dict, Any, Optional
import structlog

logger = structlog.get_logger()


class DockerManager:
    """Manages Docker containers for task execution"""
    
    def __init__(self):
        self.client = docker.from_env()
    
    def create_container(
        self,
        image: str,
        task_id: str,
        workspace_path: str = "/workspace"
    ) -> docker.models.containers.Container:
        """Create isolated container for task execution"""
        try:
            container = self.client.containers.run(
                image=image,
                name=f"swebench-{task_id}",
                detach=True,
                mem_limit="4g",
                cpu_quota=200000,  # 2 CPUs
                network_mode="none",  # No internet access
                auto_remove=False,  # Manual cleanup
                working_dir=workspace_path,
                environment={
                    "TASK_ID": task_id,
                    "PYTHONPATH": workspace_path
                },
                volumes={
                    # Mount workspace if needed
                }
            )
            
            logger.info("container_created", task_id=task_id, container_id=container.short_id)
            return container
            
        except docker.errors.ImageNotFound:
            logger.error("docker_image_not_found", image=image)
            raise ValueError(f"Docker image not found: {image}")
        except Exception as e:
            logger.error("container_creation_failed", error=str(e))
            raise
    
    def setup_repository(
        self,
        container: docker.models.containers.Container,
        repo_url: str,
        base_commit: str
    ) -> bool:
        """Clone repository and checkout base commit"""
        try:
            # Clone repository
            exit_code, output = container.exec_run(
                f"git clone {repo_url} /workspace",
                workdir="/"
            )
            
            if exit_code != 0:
                logger.error("git_clone_failed", output=output.decode())
                return False
            
            # Checkout base commit
            exit_code, output = container.exec_run(
                f"git checkout {base_commit}",
                workdir="/workspace"
            )
            
            if exit_code != 0:
                logger.error("git_checkout_failed", output=output.decode())
                return False
            
            logger.info("repository_setup_complete", commit=base_commit)
            return True
            
        except Exception as e:
            logger.error("repository_setup_failed", error=str(e))
            return False
    
    def apply_patch(
        self,
        container: docker.models.containers.Container,
        patch: str
    ) -> bool:
        """Apply generated patch to repository"""
        try:
            # Write patch to file
            patch_escaped = patch.replace("'", "'\\''")
            exit_code, output = container.exec_run(
                f"bash -c 'echo \"{patch_escaped}\" > /tmp/patch.diff'",
                workdir="/workspace"
            )
            
            if exit_code != 0:
                logger.error("patch_write_failed", output=output.decode())
                return False
            
            # Apply patch
            exit_code, output = container.exec_run(
                "git apply /tmp/patch.diff",
                workdir="/workspace"
            )
            
            if exit_code != 0:
                logger.warning("patch_apply_failed", output=output.decode())
                return False
            
            logger.info("patch_applied_successfully")
            return True
            
        except Exception as e:
            logger.error("patch_application_failed", error=str(e))
            return False
    
    def run_tests(
        self,
        container: docker.models.containers.Container,
        test_command: str = "pytest"
    ) -> Dict[str, Any]:
        """Run test suite and parse results"""
        try:
            exit_code, output = container.exec_run(
                test_command,
                workdir="/workspace",
                environment={"PYTHONPATH": "/workspace"}
            )
            
            output_str = output.decode()
            
            # Parse pytest output
            results = self._parse_pytest_output(output_str)
            results["exit_code"] = exit_code
            results["output"] = output_str
            
            logger.info("tests_executed", **results)
            return results
            
        except Exception as e:
            logger.error("test_execution_failed", error=str(e))
            return {
                "passed": 0,
                "failed": 1,
                "errors": 1,
                "exit_code": -1,
                "output": str(e)
            }
    
    def _parse_pytest_output(self, output: str) -> Dict[str, int]:
        """Parse pytest output to extract test results"""
        import re
        
        # Look for patterns like "10 passed, 2 failed"
        passed_match = re.search(r'(\d+) passed', output)
        failed_match = re.search(r'(\d+) failed', output)
        error_match = re.search(r'(\d+) error', output)
        
        return {
            "passed": int(passed_match.group(1)) if passed_match else 0,
            "failed": int(failed_match.group(1)) if failed_match else 0,
            "errors": int(error_match.group(1)) if error_match else 0
        }
    
    def execute_command(
        self,
        container: docker.models.containers.Container,
        command: str,
        workdir: str = "/workspace"
    ) -> tuple[int, str]:
        """Execute arbitrary command in container"""
        try:
            exit_code, output = container.exec_run(
                command,
                workdir=workdir
            )
            return exit_code, output.decode()
        except Exception as e:
            logger.error("command_execution_failed", error=str(e))
            return -1, str(e)
    
    def destroy_container(
        self,
        container: docker.models.containers.Container
    ):
        """Stop and remove container"""
        try:
            container.stop(timeout=10)
            container.remove()
            logger.info("container_destroyed", container_id=container.short_id)
        except Exception as e:
            logger.error("container_cleanup_failed", error=str(e))
    
    def cleanup_all(self, prefix: str = "swebench-"):
        """Cleanup all containers with given prefix"""
        try:
            containers = self.client.containers.list(all=True)
            for container in containers:
                if container.name.startswith(prefix):
                    try:
                        container.stop(timeout=5)
                        container.remove()
                        logger.info("container_cleaned", name=container.name)
                    except:
                        pass
        except Exception as e:
            logger.error("cleanup_all_failed", error=str(e))
