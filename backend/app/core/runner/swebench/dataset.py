import json
from typing import List, Dict, Any, Optional
from pathlib import Path
import structlog

logger = structlog.get_logger()


# SWE-bench dataset URLs
SWEBENCH_URLS = {
    "lite": "https://raw.githubusercontent.com/princeton-nlp/SWE-bench/main/swebench/harness/constants.py",
    "verified": "https://raw.githubusercontent.com/princeton-nlp/SWE-bench/main/swebench/harness/constants.py",
    "full": "https://raw.githubusercontent.com/princeton-nlp/SWE-bench/main/swebench/harness/constants.py"
}

# Docker images for different repositories
DOCKER_IMAGES = {
    "django": "swe-bench/sweb.eval.x86_64.django:latest",
    "scikit-learn": "swe-bench/sweb.eval.x86_64.scikit-learn:latest",
    "flask": "swe-bench/sweb.eval.x86_64.flask:latest",
    "requests": "swe-bench/sweb.eval.x86_64.requests:latest",
    "matplotlib": "swe-bench/sweb.eval.x86_64.matplotlib:latest",
    "pytest": "swe-bench/sweb.eval.x86_64.pytest:latest",
    "sympy": "swe-bench/sweb.eval.x86_64.sympy:latest",
    "default": "swe-bench/sweb.eval:x86_64.latest"
}


class SWEBenchDataset:
    """SWE-bench dataset loader and manager"""
    
    def __init__(self, dataset_path: str = "./data/swebench"):
        self.dataset_path = Path(dataset_path)
        self.dataset_path.mkdir(parents=True, exist_ok=True)
    
    def load_dataset(self, version: str = "lite") -> List[Dict[str, Any]]:
        """Load SWE-bench dataset"""
        # For now, return mock data
        # In production, this would download and parse the actual dataset
        
        if version == "lite":
            return self._get_lite_dataset()
        elif version == "verified":
            return self._get_verified_dataset()
        else:
            return self._get_full_dataset()
    
    def _get_lite_dataset(self) -> List[Dict[str, Any]]:
        """Get SWE-bench lite dataset (300 tasks)"""
        # Mock data for development
        # In production, load from actual SWE-bench dataset
        return [
            {
                "task_id": "django__django-11001",
                "repo": "django/django",
                "repo_url": "https://github.com/django/django",
                "base_commit": "419a78300f7cd27611196e1e464d50fd0385ff27",
                "problem_statement": "Fix bug in management commands",
                "hints_text": "",
                "test_patch": "",
                "test_command": "pytest tests/",
                "created_at": "2020-01-01"
            },
            {
                "task_id": "scikit-learn__scikit-learn-10293",
                "repo": "scikit-learn/scikit-learn",
                "repo_url": "https://github.com/scikit-learn/scikit-learn",
                "base_commit": "7e85a6d1f038bbb932b36f18d75df6be5c3c0c3e",
                "problem_statement": "Fix issue in preprocessing",
                "hints_text": "",
                "test_patch": "",
                "test_command": "pytest sklearn/tests/",
                "created_at": "2020-01-01"
            }
            # In production, this would load all 300 tasks
        ]
    
    def _get_verified_dataset(self) -> List[Dict[str, Any]]:
        """Get SWE-bench verified dataset (500 tasks)"""
        # Similar to lite but with verified tasks
        return self._get_lite_dataset()  # Mock
    
    def _get_full_dataset(self) -> List[Dict[str, Any]]:
        """Get full SWE-bench dataset (2294 tasks)"""
        # Full dataset
        return self._get_lite_dataset()  # Mock
    
    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get specific task by ID"""
        # In production, load from dataset
        tasks = self._get_lite_dataset()
        for task in tasks:
            if task["task_id"] == task_id:
                return task
        return None
    
    def get_docker_image(self, task_id: str) -> str:
        """Get Docker image for task"""
        # Extract repo from task_id (e.g., "django__django-11001")
        repo = task_id.split("__")[0]
        return DOCKER_IMAGES.get(repo, DOCKER_IMAGES["default"])


def load_swebench_task(task_id: str) -> Dict[str, Any]:
    """Helper function to load a single task"""
    dataset = SWEBenchDataset()
    task = dataset.get_task(task_id)
    if not task:
        raise ValueError(f"Task not found: {task_id}")
    return task


def get_image_for_task(task_id: str) -> str:
    """Helper function to get Docker image for task"""
    dataset = SWEBenchDataset()
    return dataset.get_docker_image(task_id)


__all__ = ["SWEBenchDataset", "load_swebench_task", "get_image_for_task"]
