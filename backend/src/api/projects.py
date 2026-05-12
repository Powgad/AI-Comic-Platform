from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from src.core.database import get_db
from src.core.dependencies import get_current_active_user
from src.models.user import User
from src.models.schemas import (
    ProjectCreate, ProjectUpdate, ProjectResponse,
    TaskCreate, TaskUpdate, TaskResponse,
    ChatRequest, ChatResponse, ChatMessageResponse
)
from src.services.project_service import project_service

router = APIRouter(prefix="/api/v1/projects", tags=["项目"])

# ===== 项目管理 =====

@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: ProjectCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """创建新项目"""
    try:
        project = await project_service.create_project(
            current_user.id,
            project_data,
            db
        )
        return ProjectResponse.model_validate(project)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("", response_model=List[ProjectResponse])
async def get_projects(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户的项目列表"""
    try:
        projects = await project_service.get_user_projects(
            current_user.id,
            skip=skip,
            limit=limit,
            status=status,
            db=db
        )
        return [ProjectResponse.model_validate(p) for p in projects]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """获取项目详情"""
    try:
        project = await project_service.get_project_by_id(
            project_id,
            current_user.id,
            db
        )
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="项目不存在"
            )
        return ProjectResponse.model_validate(project)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """更新项目"""
    try:
        project = await project_service.update_project(
            project_id,
            current_user.id,
            project_data,
            db
        )
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="项目不存在"
            )
        return ProjectResponse.model_validate(project)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """删除项目"""
    try:
        success = await project_service.delete_project(
            project_id,
            current_user.id,
            db
        )
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="项目不存在"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

# ===== 任务管理 =====

@router.post("/{project_id}/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    project_id: int,
    task_data: TaskCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """创建任务"""
    try:
        task_data.project_id = project_id
        task = await project_service.create_task(
            task_data,
            current_user.id,
            db
        )
        return TaskResponse.model_validate(task)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("/{project_id}/tasks", response_model=List[TaskResponse])
async def get_tasks(
    project_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """获取项目的任务列表"""
    try:
        tasks = await project_service.get_project_tasks(
            project_id,
            current_user.id,
            db
        )
        return [TaskResponse.model_validate(t) for t in tasks]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.put("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    task_data: TaskUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """更新任务"""
    try:
        task = await project_service.update_task(
            task_id,
            current_user.id,
            task_data,
            db
        )
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="任务不存在"
            )
        return TaskResponse.model_validate(task)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# ===== AI功能 =====

@router.post("/{project_id}/generate-storyboard", response_model=TaskResponse)
async def generate_storyboard(
    project_id: int,
    style: str = "现代漫画",
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """AI生成分镜脚本"""
    try:
        task = await project_service.generate_storyboard_task(
            project_id,
            current_user.id,
            style,
            db
        )
        return TaskResponse.model_validate(task)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.post("/{project_id}/chat", response_model=ChatResponse)
async def chat_with_ai(
    project_id: int,
    chat_request: ChatRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """与AI助手对话"""
    try:
        # 验证项目ID匹配
        if chat_request.project_id != project_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="项目ID不匹配"
            )

        result = await project_service.chat_with_ai(
            project_id,
            current_user.id,
            chat_request.message,
            db
        )

        return ChatResponse(
            response=result["response"],
            messages=[ChatMessageResponse.model_validate(result["message"])]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.get("/{project_id}/chat", response_model=List[ChatMessageResponse])
async def get_chat_history(
    project_id: int,
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """获取聊天历史"""
    try:
        messages = await project_service.get_chat_history(
            project_id,
            current_user.id,
            limit=limit,
            db=db
        )
        return [ChatMessageResponse.model_validate(m) for m in messages]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )