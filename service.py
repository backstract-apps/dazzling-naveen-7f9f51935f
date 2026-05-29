from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """Orh-ZLE_sODETLma30qedNBzHaWOIb_tEIuM8jMkhH8=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_milestones(
    request: Request,
    db: Session,
):

    query = db.query(models.Milestones)

    milestones_all = query.all()
    milestones_all = (
        [new_data.to_dict() for new_data in milestones_all]
        if milestones_all
        else milestones_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"milestones_all": milestones_all},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_report_sections(
    request: Request,
    db: Session,
):

    query = db.query(models.ReportSections)

    report_sections_all = query.all()
    report_sections_all = (
        [new_data.to_dict() for new_data in report_sections_all]
        if report_sections_all
        else report_sections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_sections_all": report_sections_all},
    }
    return res


async def get_activity_log(
    request: Request,
    db: Session,
):

    query = db.query(models.ActivityLog)

    activity_log_all = query.all()
    activity_log_all = (
        [new_data.to_dict() for new_data in activity_log_all]
        if activity_log_all
        else activity_log_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"activity_log_all": activity_log_all},
    }
    return res


async def get_projects(
    request: Request,
    db: Session,
):

    query = db.query(models.Projects)

    projects_all = query.all()
    projects_all = (
        [new_data.to_dict() for new_data in projects_all]
        if projects_all
        else projects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_all": projects_all},
    }
    return res


async def get_project_members(
    request: Request,
    db: Session,
):

    query = db.query(models.ProjectMembers)

    project_members_all = query.all()
    project_members_all = (
        [new_data.to_dict() for new_data in project_members_all]
        if project_members_all
        else project_members_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"project_members_all": project_members_all},
    }
    return res


async def get_reports(
    request: Request,
    db: Session,
):

    query = db.query(models.Reports)

    reports_all = query.all()
    reports_all = (
        [new_data.to_dict() for new_data in reports_all] if reports_all else reports_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reports_all": reports_all},
    }
    return res


async def get_risks(
    request: Request,
    db: Session,
):

    query = db.query(models.Risks)

    risks_all = query.all()
    risks_all = (
        [new_data.to_dict() for new_data in risks_all] if risks_all else risks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"risks_all": risks_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """Orh-ZLE_sODETLma30qedNBzHaWOIb_tEIuM8jMkhH8="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_milestones_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Milestones)
    query = query.filter(and_(models.Milestones.id == id))

    milestones_one = query.first()

    milestones_one = (
        (
            milestones_one.to_dict()
            if hasattr(milestones_one, "to_dict")
            else vars(milestones_one)
        )
        if milestones_one
        else milestones_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"milestones_one": milestones_one},
    }
    return res


async def post_milestones(
    request: Request,
    db: Session,
    raw_data: schemas.PostMilestones,
):
    project_id: Union[int, float] = raw_data.project_id
    owner_id: Union[int, float] = raw_data.owner_id
    title: str = raw_data.title
    description: str = raw_data.description
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "owner_id": owner_id,
        "project_id": project_id,
        "description": description,
        "due_date_dt": due_date_dt,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_milestones = models.Milestones(**record_to_be_added)
    db.add(new_milestones)
    db.commit()
    db.refresh(new_milestones)
    milestones_inserted_record = new_milestones.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"milestones_inserted_record": milestones_inserted_record},
    }
    return res


async def put_milestones_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMilestonesId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    owner_id: Union[int, float] = raw_data.owner_id
    title: str = raw_data.title
    description: str = raw_data.description
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Milestones)
    query = query.filter(and_(models.Milestones.id == id))
    milestones_edited_record = query.first()

    if milestones_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "owner_id": owner_id,
            "project_id": project_id,
            "description": description,
            "due_date_dt": due_date_dt,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(milestones_edited_record, key, value)

        db.commit()

        db.refresh(milestones_edited_record)

        milestones_edited_record = (
            milestones_edited_record.to_dict()
            if hasattr(milestones_edited_record, "to_dict")
            else vars(milestones_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"milestones_edited_record": milestones_edited_record},
    }
    return res


async def delete_milestones_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Milestones)
    query = query.filter(and_(models.Milestones.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        milestones_deleted = record_to_delete.to_dict()
    else:
        milestones_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"milestones_deleted": milestones_deleted},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    project_id: Union[int, float] = raw_data.project_id
    report_id: Union[int, float] = raw_data.report_id
    type: str = raw_data.type
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "type": type,
        "is_read": is_read,
        "message": message,
        "user_id": user_id,
        "report_id": report_id,
        "project_id": project_id,
        "created_at_dt": created_at_dt,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    project_id: Union[int, float] = raw_data.project_id
    report_id: Union[int, float] = raw_data.report_id
    type: str = raw_data.type
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "is_read": is_read,
            "message": message,
            "user_id": user_id,
            "report_id": report_id,
            "project_id": project_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_activity_log_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ActivityLog)
    query = query.filter(and_(models.ActivityLog.id == id))

    activity_log_one = query.first()

    activity_log_one = (
        (
            activity_log_one.to_dict()
            if hasattr(activity_log_one, "to_dict")
            else vars(activity_log_one)
        )
        if activity_log_one
        else activity_log_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"activity_log_one": activity_log_one},
    }
    return res


async def post_activity_log(
    request: Request,
    db: Session,
    raw_data: schemas.PostActivityLog,
):
    user_id: Union[int, float] = raw_data.user_id
    project_id: Union[int, float] = raw_data.project_id
    report_id: Union[int, float] = raw_data.report_id
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    action: str = raw_data.action
    metadata: str = raw_data.metadata
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "action": action,
        "user_id": user_id,
        "metadata": metadata,
        "entity_id": entity_id,
        "report_id": report_id,
        "project_id": project_id,
        "entity_type": entity_type,
        "created_at_dt": created_at_dt,
    }
    new_activity_log = models.ActivityLog(**record_to_be_added)
    db.add(new_activity_log)
    db.commit()
    db.refresh(new_activity_log)
    activity_log_inserted_record = new_activity_log.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"activity_log_inserted_record": activity_log_inserted_record},
    }
    return res


async def put_activity_log_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutActivityLogId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    project_id: Union[int, float] = raw_data.project_id
    report_id: Union[int, float] = raw_data.report_id
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    action: str = raw_data.action
    metadata: str = raw_data.metadata
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ActivityLog)
    query = query.filter(and_(models.ActivityLog.id == id))
    activity_log_edited_record = query.first()

    if activity_log_edited_record:
        for key, value in {
            "id": id,
            "action": action,
            "user_id": user_id,
            "metadata": metadata,
            "entity_id": entity_id,
            "report_id": report_id,
            "project_id": project_id,
            "entity_type": entity_type,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(activity_log_edited_record, key, value)

        db.commit()

        db.refresh(activity_log_edited_record)

        activity_log_edited_record = (
            activity_log_edited_record.to_dict()
            if hasattr(activity_log_edited_record, "to_dict")
            else vars(activity_log_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"activity_log_edited_record": activity_log_edited_record},
    }
    return res


async def delete_activity_log_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ActivityLog)
    query = query.filter(and_(models.ActivityLog.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        activity_log_deleted = record_to_delete.to_dict()
    else:
        activity_log_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"activity_log_deleted": activity_log_deleted},
    }
    return res


async def get_project_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProjectMembers)
    query = query.filter(and_(models.ProjectMembers.id == id))

    project_members_one = query.first()

    project_members_one = (
        (
            project_members_one.to_dict()
            if hasattr(project_members_one, "to_dict")
            else vars(project_members_one)
        )
        if project_members_one
        else project_members_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"project_members_one": project_members_one},
    }
    return res


async def post_project_members(
    request: Request,
    db: Session,
    raw_data: schemas.PostProjectMembers,
):
    project_id: Union[int, float] = raw_data.project_id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "project_id": project_id,
        "joined_at_dt": joined_at_dt,
    }
    new_project_members = models.ProjectMembers(**record_to_be_added)
    db.add(new_project_members)
    db.commit()
    db.refresh(new_project_members)
    project_members_inserted_record = new_project_members.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"project_members_inserted_record": project_members_inserted_record},
    }
    return res


async def put_project_members_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProjectMembersId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    query = db.query(models.ProjectMembers)
    query = query.filter(and_(models.ProjectMembers.id == id))
    project_members_edited_record = query.first()

    if project_members_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "project_id": project_id,
            "joined_at_dt": joined_at_dt,
        }.items():
            setattr(project_members_edited_record, key, value)

        db.commit()

        db.refresh(project_members_edited_record)

        project_members_edited_record = (
            project_members_edited_record.to_dict()
            if hasattr(project_members_edited_record, "to_dict")
            else vars(project_members_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"project_members_edited_record": project_members_edited_record},
    }
    return res


async def delete_project_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProjectMembers)
    query = query.filter(and_(models.ProjectMembers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        project_members_deleted = record_to_delete.to_dict()
    else:
        project_members_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"project_members_deleted": project_members_deleted},
    }
    return res


async def get_reports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reports)
    query = query.filter(and_(models.Reports.id == id))

    reports_one = query.first()

    reports_one = (
        (
            reports_one.to_dict()
            if hasattr(reports_one, "to_dict")
            else vars(reports_one)
        )
        if reports_one
        else reports_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reports_one": reports_one},
    }
    return res


async def post_reports(
    request: Request,
    db: Session,
    raw_data: schemas.PostReports,
):
    project_id: Union[int, float] = raw_data.project_id
    created_by: Union[int, float] = raw_data.created_by
    title: str = raw_data.title
    template_type: str = raw_data.template_type
    status: str = raw_data.status
    content: str = raw_data.content
    share_token: str = raw_data.share_token
    share_token_expires_dt: str = convert_to_datetime(raw_data.share_token_expires_dt)
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "content": content,
        "created_by": created_by,
        "project_id": project_id,
        "share_token": share_token,
        "created_at_dt": created_at_dt,
        "template_type": template_type,
        "updated_at_dt": updated_at_dt,
        "published_at_dt": published_at_dt,
        "share_token_expires_dt": share_token_expires_dt,
    }
    new_reports = models.Reports(**record_to_be_added)
    db.add(new_reports)
    db.commit()
    db.refresh(new_reports)
    reports_inserted_record = new_reports.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reports_inserted_record": reports_inserted_record},
    }
    return res


async def put_reports_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReportsId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    created_by: Union[int, float] = raw_data.created_by
    title: str = raw_data.title
    template_type: str = raw_data.template_type
    status: str = raw_data.status
    content: str = raw_data.content
    share_token: str = raw_data.share_token
    share_token_expires_dt: str = convert_to_datetime(raw_data.share_token_expires_dt)
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Reports)
    query = query.filter(and_(models.Reports.id == id))
    reports_edited_record = query.first()

    if reports_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "content": content,
            "created_by": created_by,
            "project_id": project_id,
            "share_token": share_token,
            "created_at_dt": created_at_dt,
            "template_type": template_type,
            "updated_at_dt": updated_at_dt,
            "published_at_dt": published_at_dt,
            "share_token_expires_dt": share_token_expires_dt,
        }.items():
            setattr(reports_edited_record, key, value)

        db.commit()

        db.refresh(reports_edited_record)

        reports_edited_record = (
            reports_edited_record.to_dict()
            if hasattr(reports_edited_record, "to_dict")
            else vars(reports_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reports_edited_record": reports_edited_record},
    }
    return res


async def delete_reports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reports)
    query = query.filter(and_(models.Reports.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reports_deleted = record_to_delete.to_dict()
    else:
        reports_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reports_deleted": reports_deleted},
    }
    return res


async def get_report_sections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReportSections)
    query = query.filter(and_(models.ReportSections.id == id))

    report_sections_one = query.first()

    report_sections_one = (
        (
            report_sections_one.to_dict()
            if hasattr(report_sections_one, "to_dict")
            else vars(report_sections_one)
        )
        if report_sections_one
        else report_sections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_sections_one": report_sections_one},
    }
    return res


async def post_report_sections(
    request: Request,
    db: Session,
    raw_data: schemas.PostReportSections,
):
    report_id: Union[int, float] = raw_data.report_id
    section_type: str = raw_data.section_type
    title: str = raw_data.title
    content: str = raw_data.content
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "content": content,
        "report_id": report_id,
        "sort_order": sort_order,
        "section_type": section_type,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_report_sections = models.ReportSections(**record_to_be_added)
    db.add(new_report_sections)
    db.commit()
    db.refresh(new_report_sections)
    report_sections_inserted_record = new_report_sections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_sections_inserted_record": report_sections_inserted_record},
    }
    return res


async def put_report_sections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReportSectionsId,
):
    id: str = raw_data.id
    report_id: Union[int, float] = raw_data.report_id
    section_type: str = raw_data.section_type
    title: str = raw_data.title
    content: str = raw_data.content
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ReportSections)
    query = query.filter(and_(models.ReportSections.id == id))
    report_sections_edited_record = query.first()

    if report_sections_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "content": content,
            "report_id": report_id,
            "sort_order": sort_order,
            "section_type": section_type,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(report_sections_edited_record, key, value)

        db.commit()

        db.refresh(report_sections_edited_record)

        report_sections_edited_record = (
            report_sections_edited_record.to_dict()
            if hasattr(report_sections_edited_record, "to_dict")
            else vars(report_sections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_sections_edited_record": report_sections_edited_record},
    }
    return res


async def delete_report_sections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReportSections)
    query = query.filter(and_(models.ReportSections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        report_sections_deleted = record_to_delete.to_dict()
    else:
        report_sections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_sections_deleted": report_sections_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """Orh-ZLE_sODETLma30qedNBzHaWOIb_tEIuM8jMkhH8="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_projects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Projects)
    query = query.filter(and_(models.Projects.id == id))

    projects_one = query.first()

    projects_one = (
        (
            projects_one.to_dict()
            if hasattr(projects_one, "to_dict")
            else vars(projects_one)
        )
        if projects_one
        else projects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_one": projects_one},
    }
    return res


async def post_projects(
    request: Request,
    db: Session,
    raw_data: schemas.PostProjects,
):
    owner_id: Union[int, float] = raw_data.owner_id
    name: str = raw_data.name
    description: str = raw_data.description
    status: str = raw_data.status
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "status": status,
        "owner_id": owner_id,
        "description": description,
        "end_date_dt": end_date_dt,
        "created_at_dt": created_at_dt,
        "start_date_dt": start_date_dt,
    }
    new_projects = models.Projects(**record_to_be_added)
    db.add(new_projects)
    db.commit()
    db.refresh(new_projects)
    projects_inserted_record = new_projects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_inserted_record": projects_inserted_record},
    }
    return res


async def put_projects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProjectsId,
):
    id: str = raw_data.id
    owner_id: Union[int, float] = raw_data.owner_id
    name: str = raw_data.name
    description: str = raw_data.description
    status: str = raw_data.status
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Projects)
    query = query.filter(and_(models.Projects.id == id))
    projects_edited_record = query.first()

    if projects_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "status": status,
            "owner_id": owner_id,
            "description": description,
            "end_date_dt": end_date_dt,
            "created_at_dt": created_at_dt,
            "start_date_dt": start_date_dt,
        }.items():
            setattr(projects_edited_record, key, value)

        db.commit()

        db.refresh(projects_edited_record)

        projects_edited_record = (
            projects_edited_record.to_dict()
            if hasattr(projects_edited_record, "to_dict")
            else vars(projects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_edited_record": projects_edited_record},
    }
    return res


async def delete_projects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Projects)
    query = query.filter(and_(models.Projects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        projects_deleted = record_to_delete.to_dict()
    else:
        projects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_deleted": projects_deleted},
    }
    return res


async def get_risks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Risks)
    query = query.filter(and_(models.Risks.id == id))

    risks_one = query.first()

    risks_one = (
        (risks_one.to_dict() if hasattr(risks_one, "to_dict") else vars(risks_one))
        if risks_one
        else risks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"risks_one": risks_one},
    }
    return res


async def post_risks(
    request: Request,
    db: Session,
    raw_data: schemas.PostRisks,
):
    project_id: Union[int, float] = raw_data.project_id
    owner_id: Union[int, float] = raw_data.owner_id
    title: str = raw_data.title
    description: str = raw_data.description
    severity: str = raw_data.severity
    probability: str = raw_data.probability
    status: str = raw_data.status
    mitigation_plan: str = raw_data.mitigation_plan
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "owner_id": owner_id,
        "severity": severity,
        "project_id": project_id,
        "description": description,
        "probability": probability,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "mitigation_plan": mitigation_plan,
    }
    new_risks = models.Risks(**record_to_be_added)
    db.add(new_risks)
    db.commit()
    db.refresh(new_risks)
    risks_inserted_record = new_risks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"risks_inserted_record": risks_inserted_record},
    }
    return res


async def put_risks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRisksId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    owner_id: Union[int, float] = raw_data.owner_id
    title: str = raw_data.title
    description: str = raw_data.description
    severity: str = raw_data.severity
    probability: str = raw_data.probability
    status: str = raw_data.status
    mitigation_plan: str = raw_data.mitigation_plan
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Risks)
    query = query.filter(and_(models.Risks.id == id))
    risks_edited_record = query.first()

    if risks_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "owner_id": owner_id,
            "severity": severity,
            "project_id": project_id,
            "description": description,
            "probability": probability,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "mitigation_plan": mitigation_plan,
        }.items():
            setattr(risks_edited_record, key, value)

        db.commit()

        db.refresh(risks_edited_record)

        risks_edited_record = (
            risks_edited_record.to_dict()
            if hasattr(risks_edited_record, "to_dict")
            else vars(risks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"risks_edited_record": risks_edited_record},
    }
    return res


async def delete_risks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Risks)
    query = query.filter(and_(models.Risks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        risks_deleted = record_to_delete.to_dict()
    else:
        risks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"risks_deleted": risks_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICIwOTIuYWtoaWxlc2hzYWluaUBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI0MzRlYzUyZGUyMGQ0Y2EyYTU2N2RlMTE5ZWRhNGNlNyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJBa2hpbGVzaFNhaW5pIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgwNjYwNzIxLCAiZXhwaXJ5X3RpbWUiOiAxNzgwNjYwNzIxfbrX7SktFimDNk_Q5HCdSWpfYEc1EC6bl2u-KniKESyisYhlGAQH0N9xcpTgKfkD_V1EnXbEBTcgaAbrsROoBgE",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_50376824ce0941bc8c88a00873781eab",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
