from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import mysql.connector
import uvicorn

app = FastAPI(title="AgenticAI Admin Portal")

templates = Jinja2Templates(directory=r"C:\Users\anirudh.mishra\Downloads\Repo\python\project\templates")


def get_db():
    return mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password="changeme",
        database="agentic_ai"
    )


@app.get("/", response_class=HTMLResponse)
def home(request: Request):

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            id,
            username,
            role,
            email,
            department,
            active,
            failed_login_attempts,
            password_updated_at,
            password_hash
        FROM users
        ORDER BY id
    """)

    users = cursor.fetchall()

    total_users = len(users)

    admins = len(
        [u for u in users if u["role"] == "Admin"]
    )

    cursor.close()
    conn.close()

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "users": users,
            "total_users": total_users,
            "admins": admins
        }
        
    )


@app.post("/add")
def add_user(
        username: str = Form(...),
        email: str = Form(...),
        role: str = Form(...)
):

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO users
        (
            username,
            role,
            email,
            password_hash
        )
        VALUES
        (
            %s,%s,%s,%s
        )
        """,
        (
            username,
            role,
            email,
            "samplehash"
        )
    )

    conn.commit()

    cursor.close()
    conn.close()

    return RedirectResponse(
        "/",
        status_code=303
    )


@app.post("/update/{user_id}")
def update_user(
        user_id: int,
        username: str = Form(...),
        email: str = Form(...),
        role: str = Form(...)
):

    conn = get_db()

    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE users
        SET
            username=%s,
            email=%s,
            role=%s
        WHERE id=%s
        """,
        (
            username,
            email,
            role,
            user_id
        )
    )

    conn.commit()

    cursor.close()
    conn.close()

    return RedirectResponse(
        "/",
        status_code=303
    )


@app.get("/delete/{user_id}")
def delete_user(user_id: int):

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM users WHERE id=%s",
        (user_id,)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return RedirectResponse(
        "/",
        status_code=303
    )


@app.post("/query")
def execute_query(
        query: str = Form(...)
):

    try:

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(query)

        conn.commit()

        cursor.close()
        conn.close()

        return RedirectResponse(
            "/",
            status_code=303
        )

    except Exception as e:

        return HTMLResponse(
            f"""
            <h2>Query Error</h2>
            <pre>{str(e)}</pre>
            """
        )


if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )