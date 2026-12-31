"""Friends and external links (links) public grouped read and admin CRUD endpoints."""

from __future__ import annotations

from collections import OrderedDict
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from ..auth import require_admin
from ..database import get_db
from ..schemas import LinkCreate, LinkGroup, LinkItem, LinksResponse, LinkUpdate

router = APIRouter(prefix="/api/links", tags=["links"])


def _row_to_link(row) -> LinkItem:
    return LinkItem(
        id=row["id"],
        name=row["name"],
        url=row["url"],
        description=row["description"],
        category=row["category"],
        sort_order=row["sort_order"],
        created_at=row["created_at"],
    )


@router.get("", response_model=LinksResponse)
def list_links(category: Optional[str] = Query(None)) -> LinksResponse:
    """Return ordered links both as a flat list and grouped by category."""
    with get_db() as conn:
        if category:
            rows = conn.execute(
                """
                SELECT * FROM links
                WHERE UPPER(category) = UPPER(?)
                ORDER BY sort_order ASC, id ASC
                """,
                (category.strip(),),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM links ORDER BY sort_order ASC, id ASC"
            ).fetchall()

    items = [_row_to_link(r) for r in rows]
    grouped: OrderedDict[str, list[LinkItem]] = OrderedDict()
    for item in items:
        grouped.setdefault(item.category, []).append(item)

    groups = [LinkGroup(category=cat, items=cat_items) for cat, cat_items in grouped.items()]
    return LinksResponse(items=items, groups=groups)


@router.post(
    "",
    response_model=LinkItem,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_link(payload: LinkCreate) -> LinkItem:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cat = payload.category.strip().upper() or "FRIEND"
    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO links (name, url, description, category, sort_order, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                payload.name.strip(),
                payload.url.strip(),
                payload.description.strip(),
                cat,
                payload.sort_order,
                now,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM links WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return _row_to_link(row)


@router.put("/{link_id}", response_model=LinkItem, dependencies=[Depends(require_admin)])
def update_link(link_id: int, payload: LinkUpdate) -> LinkItem:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM links WHERE id = ?", (link_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"Link id={link_id} not found.")

        updates: dict[str, object] = {}
        if payload.name is not None:
            updates["name"] = payload.name.strip()
        if payload.url is not None:
            updates["url"] = payload.url.strip()
        if payload.description is not None:
            updates["description"] = payload.description.strip()
        if payload.category is not None:
            updates["category"] = payload.category.strip().upper() or "FRIEND"
        if payload.sort_order is not None:
            updates["sort_order"] = payload.sort_order

        if updates:
            set_clause = ", ".join(f"{col} = ?" for col in updates)
            conn.execute(
                f"UPDATE links SET {set_clause} WHERE id = ?",
                (*updates.values(), link_id),
            )
            conn.commit()

        updated = conn.execute("SELECT * FROM links WHERE id = ?", (link_id,)).fetchone()
    return _row_to_link(updated)


@router.delete(
    "/{link_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_link(link_id: int) -> None:
    with get_db() as conn:
        cur = conn.execute("DELETE FROM links WHERE id = ?", (link_id,))
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail=f"Link id={link_id} not found.")
