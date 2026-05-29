from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ActivityLog(BaseModel):
    user_id: Optional[Union[int, float]]=None
    project_id: Optional[Union[int, float]]=None
    report_id: Optional[Union[int, float]]=None
    entity_type: str
    entity_id: int
    action: str
    metadata: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadActivityLog(BaseModel):
    user_id: Optional[Union[int, float]]=None
    project_id: Optional[Union[int, float]]=None
    report_id: Optional[Union[int, float]]=None
    entity_type: str
    entity_id: int
    action: str
    metadata: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Milestones(BaseModel):
    project_id: int
    owner_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    due_date_dt: Optional[Any]=None
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMilestones(BaseModel):
    project_id: int
    owner_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    due_date_dt: Optional[Any]=None
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    project_id: Optional[Union[int, float]]=None
    report_id: Optional[Union[int, float]]=None
    type: str
    message: str
    is_read: int
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    project_id: Optional[Union[int, float]]=None
    report_id: Optional[Union[int, float]]=None
    type: str
    message: str
    is_read: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProjectMembers(BaseModel):
    project_id: int
    user_id: int
    role: str
    joined_at_dt: Optional[Any]=None


class ReadProjectMembers(BaseModel):
    project_id: int
    user_id: int
    role: str
    joined_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Projects(BaseModel):
    owner_id: int
    name: str
    description: Optional[str]=None
    status: str
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadProjects(BaseModel):
    owner_id: int
    name: str
    description: Optional[str]=None
    status: str
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ReportSections(BaseModel):
    report_id: int
    section_type: str
    title: str
    content: Optional[str]=None
    sort_order: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadReportSections(BaseModel):
    report_id: int
    section_type: str
    title: str
    content: Optional[str]=None
    sort_order: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reports(BaseModel):
    project_id: int
    created_by: int
    title: str
    template_type: Optional[str]=None
    status: str
    content: Optional[str]=None
    share_token: Optional[str]=None
    share_token_expires_dt: Optional[Any]=None
    published_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadReports(BaseModel):
    project_id: int
    created_by: int
    title: str
    template_type: Optional[str]=None
    status: str
    content: Optional[str]=None
    share_token: Optional[str]=None
    share_token_expires_dt: Optional[Any]=None
    published_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Risks(BaseModel):
    project_id: int
    owner_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    severity: str
    probability: Optional[str]=None
    status: str
    mitigation_plan: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadRisks(BaseModel):
    project_id: int
    owner_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    severity: str
    probability: Optional[str]=None
    status: str
    mitigation_plan: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostMilestones(BaseModel):
    project_id: int = Field(...)
    owner_id: Optional[int]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    due_date_dt: Optional[str]=None
    status: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMilestonesId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: int = Field(...)
    owner_id: Optional[int]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    due_date_dt: Optional[str]=None
    status: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: int = Field(...)
    project_id: Optional[int]=None
    report_id: Optional[int]=None
    type: str = Field(..., max_length=100)
    message: str = Field(..., max_length=100)
    is_read: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    project_id: Optional[int]=None
    report_id: Optional[int]=None
    type: str = Field(..., max_length=100)
    message: str = Field(..., max_length=100)
    is_read: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostActivityLog(BaseModel):
    user_id: Optional[int]=None
    project_id: Optional[int]=None
    report_id: Optional[int]=None
    entity_type: str = Field(..., max_length=100)
    entity_id: int = Field(...)
    action: str = Field(..., max_length=100)
    metadata: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutActivityLogId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[int]=None
    project_id: Optional[int]=None
    report_id: Optional[int]=None
    entity_type: str = Field(..., max_length=100)
    entity_id: int = Field(...)
    action: str = Field(..., max_length=100)
    metadata: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProjectMembers(BaseModel):
    project_id: int = Field(...)
    user_id: int = Field(...)
    role: str = Field(..., max_length=50)
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProjectMembersId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: int = Field(...)
    user_id: int = Field(...)
    role: str = Field(..., max_length=50)
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReports(BaseModel):
    project_id: int = Field(...)
    created_by: int = Field(...)
    title: str = Field(..., max_length=255)
    template_type: Optional[str]=None
    status: str = Field(..., max_length=50)
    content: Optional[str]=None
    share_token: Optional[str]=None
    share_token_expires_dt: Optional[str]=None
    published_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReportsId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: int = Field(...)
    created_by: int = Field(...)
    title: str = Field(..., max_length=255)
    template_type: Optional[str]=None
    status: str = Field(..., max_length=50)
    content: Optional[str]=None
    share_token: Optional[str]=None
    share_token_expires_dt: Optional[str]=None
    published_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReportSections(BaseModel):
    report_id: int = Field(...)
    section_type: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    content: Optional[str]=None
    sort_order: int = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReportSectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    report_id: int = Field(...)
    section_type: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    content: Optional[str]=None
    sort_order: int = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostProjects(BaseModel):
    owner_id: int = Field(...)
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    status: str = Field(..., max_length=50)
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProjectsId(BaseModel):
    id: str = Field(..., max_length=100)
    owner_id: int = Field(...)
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    status: str = Field(..., max_length=50)
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRisks(BaseModel):
    project_id: int = Field(...)
    owner_id: Optional[int]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    severity: str = Field(..., max_length=50)
    probability: Optional[str]=None
    status: str = Field(..., max_length=50)
    mitigation_plan: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRisksId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: int = Field(...)
    owner_id: Optional[int]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    severity: str = Field(..., max_length=50)
    probability: Optional[str]=None
    status: str = Field(..., max_length=50)
    mitigation_plan: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetMilestonesIdQueryParams(BaseModel):
    """Query parameter validation for get_milestones_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMilestonesIdQueryParams(BaseModel):
    """Query parameter validation for delete_milestones_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetActivityLogIdQueryParams(BaseModel):
    """Query parameter validation for get_activity_log_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteActivityLogIdQueryParams(BaseModel):
    """Query parameter validation for delete_activity_log_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProjectMembersIdQueryParams(BaseModel):
    """Query parameter validation for get_project_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProjectMembersIdQueryParams(BaseModel):
    """Query parameter validation for delete_project_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReportsIdQueryParams(BaseModel):
    """Query parameter validation for get_reports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReportsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReportSectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_report_sections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReportSectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_report_sections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProjectsIdQueryParams(BaseModel):
    """Query parameter validation for get_projects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProjectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_projects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRisksIdQueryParams(BaseModel):
    """Query parameter validation for get_risks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRisksIdQueryParams(BaseModel):
    """Query parameter validation for delete_risks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
