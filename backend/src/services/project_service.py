from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from typing import List, Optional
from src.models.project import Project, Task, ChatMessage, ProjectStatus
from src.models.schemas import ProjectCreate, ProjectUpdate, TaskCreate, TaskUpdate
from src.services.ai_service import ai_service

class ProjectService:
    """项目服务"""

    async def create_project(
        self,
        user_id: int,
        project_data: ProjectCreate,
        db: AsyncSession
    ) -> Project:
        """创建新项目"""
        project = Project(
            user_id=user_id,
            **project_data.model_dump()
        )

        db.add(project)
        await db.commit()
        await db.refresh(project)

        return project

    async def get_user_projects(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 20,
        status: Optional[str] = None,
        db: AsyncSession = None
    ) -> List[Project]:
        """获取用户的项目列表"""
        query = select(Project).where(Project.user_id == user_id)

        if status:
            query = query.where(Project.status == status)

        query = query.order_by(Project.created_at.desc()).offset(skip).limit(limit)

        result = await db.execute(query)
        return result.scalars().all()

    async def get_project_by_id(
        self,
        project_id: int,
        user_id: int,
        db: AsyncSession
    ) -> Optional[Project]:
        """根据ID获取项目"""
        result = await db.execute(
            select(Project).where(
                and_(
                    Project.id == project_id,
                    Project.user_id == user_id
                )
            )
        )
        return result.scalar_one_or_none()

    async def update_project(
        self,
        project_id: int,
        user_id: int,
        project_data: ProjectUpdate,
        db: AsyncSession
    ) -> Optional[Project]:
        """更新项目"""
        result = await db.execute(
            select(Project).where(
                and_(
                    Project.id == project_id,
                    Project.user_id == user_id
                )
            )
        )
        project = result.scalar_one_or_none()

        if not project:
            return None

        # 更新字段
        update_dict = project_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(project, field, value)

        await db.commit()
        await db.refresh(project)

        return project

    async def delete_project(
        self,
        project_id: int,
        user_id: int,
        db: AsyncSession
    ) -> bool:
        """删除项目"""
        result = await db.execute(
            select(Project).where(
                and_(
                    Project.id == project_id,
                    Project.user_id == user_id
                )
            )
        )
        project = result.scalar_one_or_none()

        if not project:
            return False

        await db.delete(project)
        await db.commit()

        return True

    async def create_task(
        self,
        task_data: TaskCreate,
        user_id: int,
        db: AsyncSession
    ) -> Task:
        """创建任务"""
        # 验证项目属于用户
        project = await self.get_project_by_id(task_data.project_id, user_id, db)
        if not project:
            raise Exception("项目不存在或无权访问")

        task = Task(
            project_id=task_data.project_id,
            title=task_data.title,
            description=task_data.description,
            task_type=task_data.task_type
        )

        db.add(task)
        await db.commit()
        await db.refresh(task)

        return task

    async def get_project_tasks(
        self,
        project_id: int,
        user_id: int,
        db: AsyncSession
    ) -> List[Task]:
        """获取项目的任务列表"""
        # 验证项目属于用户
        project = await self.get_project_by_id(project_id, user_id, db)
        if not project:
            raise Exception("项目不存在或无权访问")

        result = await db.execute(
            select(Task).where(Task.project_id == project_id)
            .order_by(Task.created_at.desc())
        )
        return result.scalars().all()

    async def update_task(
        self,
        task_id: int,
        user_id: int,
        task_data: TaskUpdate,
        db: AsyncSession
    ) -> Optional[Task]:
        """更新任务"""
        result = await db.execute(
            select(Task).where(Task.id == task_id)
        )
        task = result.scalar_one_or_none()

        if not task:
            return None

        # 验证项目属于用户
        project = await self.get_project_by_id(task.project_id, user_id, db)
        if not project:
            raise Exception("无权访问此任务")

        # 更新字段
        update_dict = task_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(task, field, value)

        await db.commit()
        await db.refresh(task)

        return task

    async def create_chat_message(
        self,
        project_id: int,
        user_id: int,
        role: str,
        content: str,
        metadata: str = None,
        db: AsyncSession = None
    ) -> ChatMessage:
        """创建聊天消息"""
        # 验证项目属于用户
        project = await self.get_project_by_id(project_id, user_id, db)
        if not project:
            raise Exception("项目不存在或无权访问")

        message = ChatMessage(
            project_id=project_id,
            role=role,
            content=content,
            metadata=metadata
        )

        db.add(message)
        await db.commit()
        await db.refresh(message)

        return message

    async def get_chat_history(
        self,
        project_id: int,
        user_id: int,
        limit: int = 50,
        db: AsyncSession = None
    ) -> List[ChatMessage]:
        """获取聊天历史"""
        # 验证项目属于用户
        project = await self.get_project_by_id(project_id, user_id, db)
        if not project:
            raise Exception("项目不存在或无权访问")

        result = await db.execute(
            select(ChatMessage)
            .where(ChatMessage.project_id == project_id)
            .order_by(ChatMessage.created_at.asc())
            .limit(limit)
        )
        return result.scalars().all()

    async def generate_storyboard_task(
        self,
        project_id: int,
        user_id: int,
        style: str = "现代漫画",
        db: AsyncSession = None
    ) -> Task:
        """生成分镜任务"""
        project = await self.get_project_by_id(project_id, user_id, db)
        if not project:
            raise Exception("项目不存在或无权访问")

        if not project.novel_content:
            raise Exception("项目没有小说内容")

        # 调用AI生成分镜
        try:
            storyboard_data = await ai_service.generate_storyboard(
                project.novel_content,
                style
            )

            # 创建任务
            task = Task(
                project_id=project_id,
                title="AI生成分镜脚本",
                description=f"使用{style}风格生成分镜",
                task_type="storyboard",
                status="completed",
                output_data=str(storyboard_data)
            )

            db.add(task)
            await db.commit()
            await db.refresh(task)

            return task

        except Exception as e:
            # 创建失败的任务
            task = Task(
                project_id=project_id,
                title="AI生成分镜脚本",
                description=f"使用{style}风格生成分镜",
                task_type="storyboard",
                status="failed",
                error_message=str(e)
            )

            db.add(task)
            await db.commit()
            await db.refresh(task)

            raise Exception(f"生成分镜失败: {str(e)}")

    async def chat_with_ai(
        self,
        project_id: int,
        user_id: int,
        user_message: str,
        db: AsyncSession = None
    ) -> dict:
        """与AI助手对话"""
        project = await self.get_project_by_id(project_id, user_id, db)
        if not project:
            raise Exception("项目不存在或无权访问")

        # 获取聊天历史
        chat_history = await self.get_chat_history(project_id, user_id, limit=20, db=db)

        # 转换为AI需要的格式
        ai_chat_history = [
            {"role": msg.role, "content": msg.content}
            for msg in chat_history
        ]

        # 构建项目上下文
        project_context = f"""
项目名称：{project.title}
项目描述：{project.description or '暂无'}
漫剧类型：{project.genre or '未指定'}
"""

        if project.novel_content:
            project_context += f"\n小说内容：{project.novel_content[:1000]}..."

        # 保存用户消息
        await self.create_chat_message(
            project_id, user_id, "user", user_message, db=db
        )

        # 调用AI
        try:
            ai_response = await ai_service.chat_assistant(
                project_context,
                user_message,
                ai_chat_history
            )

            # 保存AI回复
            ai_message = await self.create_chat_message(
                project_id, user_id, "assistant", ai_response, db=db
            )

            return {
                "response": ai_response,
                "message": ai_message.to_dict()
            }

        except Exception as e:
            raise Exception(f"AI助手回复失败: {str(e)}")

# 全局实例
project_service = ProjectService()