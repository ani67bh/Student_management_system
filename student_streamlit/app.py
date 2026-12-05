
"""
Student Management System: Streamlit frontend, Part 2 (Advanced)

The Part 1 app, extended for the Part 2 FastAPI backend:
    B1. Browse with filters      GET    /students?course=AI&min_age=20&max_age=25
    B2. Pagination               GET    /students?skip=0&limit=5
    B3. Search by name           GET    /students/search?name=ar
    B4. Statistics dashboard     GET    /students/stats
    B5. Course dropdown          (course names come from /students/stats)
    B6. Show the API's 400s      duplicate email, blank name/course
    B7. Delete all students      DELETE /students   (with a confirmation)

Run it with TWO terminals, both with the venv active:
    terminal 1, in the folder with main.py:   uvicorn main:app --reload
    terminal 2, in the folder with app.py:    streamlit run app.py
"""

import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Student Management", page_icon="🎓", layout="wide")


# ---------------------------------------------------------------------------
# Auth helpers
# ---------------------------------------------------------------------------
def get_headers():
    token = st.session_state.get("token", "")
    return {"Authorization": f"Bearer {token}"} if token else {}


def call_api(method, path, payload=None, params=None):
    try:
        return requests.request(
            method, API_URL + path,
            json=payload, params=params,
            headers=get_headers(), timeout=5
        )
    except requests.exceptions.RequestException:
        st.error(f"Can't reach the API at {API_URL}. Is uvicorn running?")
        st.stop()


def show_students(students):
    if students:
        st.dataframe(students, hide_index=True)
    else:
        st.info("No students match.")


# ---------------------------------------------------------------------------
# Login screen
# ---------------------------------------------------------------------------
if not st.session_state.get("logged_in"):
    st.title("🎓 Student Management System")
    st.subheader("Login")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", use_container_width=True)
    if submitted:
        try:
            resp = requests.post(
                f"{API_URL}/auth/login",
                json={"username": username, "password": password},
                timeout=5,
            )
            if resp.ok:
                data = resp.json()
                st.session_state.logged_in = True
                st.session_state.token = data["access_token"]
                st.session_state.username = username
                st.session_state.role = data["role"]
                st.rerun()
            else:
                st.error(resp.json().get("detail", "Login failed"))
        except requests.exceptions.ConnectionError:
            st.error(f"Can't reach the API at {API_URL}. Is the backend running?")
    st.stop()

# ---------------------------------------------------------------------------
# Sidebar — user info + logout
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(f"**Logged in as:** {st.session_state.username}")
    st.markdown(f"**Role:** {st.session_state.role.capitalize()}")
    st.divider()
    if st.button("Logout", use_container_width=True):
        st.session_state.clear()
        st.rerun()

# ---------------------------------------------------------------------------
# Main page
# ---------------------------------------------------------------------------
st.title("🎓 Student Management System")
st.caption(f"Talking to the API at {API_URL}")

tab_browse, tab_search, tab_stats, tab_add, tab_update, tab_delete = st.tabs(
    ["📋 Browse", "🔍 Search", "📊 Stats", "➕ Add", "✏️ Update", "🗑️ Delete"]
)


# ORDER MATTERS: Streamlit runs this file top to bottom on every click.
# The tabs that CHANGE data (add, update, delete) are written first; the
# stats and the Browse table are fetched AFTER them, so they already show
# a change made on this very click. (The order of the tabs on screen comes
# from the st.tabs list above, not from the order of the code.)


# B3. Search by name  →  GET /students/search?name=...
with tab_search:
    with st.form("search_form"):
        text = st.text_input("Name contains", key="search_text")
        submitted = st.form_submit_button("Search")

    if submitted:
        # No "if text is blank" check here: the API already returns 400 for a
        # blank search, so we just show its message.
        response = call_api("GET", "/students/search", params={"name": text})
        if response.ok:
            results = response.json()
            st.write(f"**{len(results)}** found")
            show_students(results)
        else:
            st.error(response.json()["detail"])


# Add a student  →  POST /students   (B6: the API may now say 400 for more reasons)
with tab_add:
    with st.form("add_form"):
        new_id = st.number_input("ID", min_value=1, step=1, key="add_id")
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Name", key="add_name")
            age = st.number_input("Age", min_value=0, max_value=120, value=18, step=1, key="add_age")
            email = st.text_input("Email", key="add_email")
            contact = st.text_input("Contact", key="add_contact")
        with col2:
            course = st.text_input("Course", key="add_course")
            city = st.text_input("City", key="add_city")
            gender = st.selectbox("Gender", ["Male", "Female", "Other"], key="add_gender")
        submitted = st.form_submit_button("Add student")

    if submitted:
        new_student = {
            "id": new_id, "name": name, "age": age, "course": course,
            "email": email, "contact": contact, "city": city, "gender": gender,
        }
        response = call_api("POST", "/students", new_student)
        if response.ok:
            st.success(f"Added {name} (ID {new_id}).")
        else:
            st.error(response.json()["detail"])


# Update a student  →  PUT /students/{student_id}
with tab_update:
    update_id = st.number_input("Student ID", min_value=1, step=1, key="update_id")
    response = call_api("GET", f"/students/{update_id}")

    if not response.ok:
        st.warning(response.json()["detail"])
    else:
        current = response.json()
        with st.form("update_form"):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Name", value=current["name"], key=f"update_name_{update_id}")
                age = st.number_input(
                    "Age", min_value=0, max_value=120, value=current["age"], step=1,
                    key=f"update_age_{update_id}",
                )
                email = st.text_input("Email", value=current["email"], key=f"update_email_{update_id}")
                contact = st.text_input("Contact", value=current.get("contact", ""), key=f"update_contact_{update_id}")
            with col2:
                course = st.text_input("Course", value=current["course"], key=f"update_course_{update_id}")
                city = st.text_input("City", value=current.get("city", ""), key=f"update_city_{update_id}")
                gender_options = ["Male", "Female", "Other"]
                gender_index = gender_options.index(current.get("gender", "Male"))
                gender = st.selectbox("Gender", gender_options, index=gender_index, key=f"update_gender_{update_id}")
            submitted = st.form_submit_button("Save changes")

        if submitted:
            changes = {
                "id": update_id, "name": name, "age": age, "course": course,
                "email": email, "contact": contact, "city": city, "gender": gender,
            }
            response = call_api("PUT", f"/students/{update_id}", changes)
            if response.ok:
                st.success(f"Updated student {update_id}.")
            else:
                st.error(response.json()["detail"])


# Delete one student  →  DELETE /students/{student_id}
# B7. Delete all students  →  DELETE /students
with tab_delete:
    st.subheader("Delete one student")
    delete_id = st.number_input("Student ID", min_value=1, step=1, key="delete_id")
    if st.button("Delete student", key="delete_button"):
        response = call_api("DELETE", f"/students/{delete_id}")
        if response.ok:
            st.success(response.json()["message"])
        else:
            st.error(response.json()["detail"])

    st.divider()

    st.subheader("Delete ALL students")
    st.warning("This empties students.json. It cannot be undone.")
    # The button stays disabled until the box is ticked: a cheap guard
    # against wiping everything with one stray click.
    sure = st.checkbox("Yes, delete all students", key="delete_all_sure")
    if st.button("Delete all", type="primary", disabled=not sure, key="delete_all_button"):
        response = call_api("DELETE", "/students")
        st.success(response.json()["message"])  # "Deleted 8 students"


# The stats are fetched once and shared: the Stats tab draws them, and the
# Browse tab takes its course list from them (B5).
stats = call_api("GET", "/students/stats").json()


# B1 + B2 + B5. Browse with filters and pages  →  GET /students?...
with tab_browse:
    # st.columns puts widgets side by side instead of one under another.
    col_course, col_age, col_size = st.columns([2, 3, 1])

    with col_course:
        # B5. The course names come from the API, not from a list typed here,
        # so a new course shows up in the dropdown as soon as it's added.
        courses = sorted(stats["students_per_course"].keys())
        course = st.selectbox("Course", ["All courses"] + courses, key="browse_course")

    with col_age:
        # A slider with a (low, high) pair as its value gives a range slider
        # and returns a tuple of two numbers.
        min_age, max_age = st.slider("Age range", 18, 100, (18, 100), key="browse_age")

    with col_size:
        page_size = st.selectbox("Per page", [3, 5, 10, 25], index=1, key="browse_size")

    page = st.number_input("Page", min_value=1, step=1, key="browse_page")

    params = {
        "min_age": min_age,
        "max_age": max_age,
        "skip": (page - 1) * page_size,  # page 1 skips 0, page 2 skips page_size, ...
        "limit": page_size,
    }
    if course != "All courses":  # leave course out entirely to get every course
        params["course"] = course

    response = call_api("GET", "/students", params=params)
    if response.ok:
        students = response.json()
        show_students(students)
        if page > 1 and not students:
            st.caption("This page is empty. Go back a page.")
    else:
        st.error(response.json()["detail"])  # 400 bad skip/limit


# B4. Statistics dashboard  →  GET /students/stats
with tab_stats:
    col_total, col_avg, col_courses = st.columns(3)
    col_total.metric("Total students", stats["total_students"])
    col_avg.metric("Average age", stats["average_age"])
    col_courses.metric("Courses", len(stats["students_per_course"]))

    if stats["students_per_course"]:
        st.subheader("Students per Course")
        rows = [{"Course": k, "Students": v} for k, v in stats["students_per_course"].items()]
        st.bar_chart(rows, x="Course", y="Students")

        col_gender, col_city = st.columns(2)
        with col_gender:
            st.subheader("Gender Distribution")
            gender_rows = [{"Gender": k, "Count": v} for k, v in stats.get("students_per_gender", {}).items()]
            if gender_rows:
                st.bar_chart(gender_rows, x="Gender", y="Count")
        with col_city:
            st.subheader("Students per City")
            city_rows = [{"City": k, "Count": v} for k, v in stats.get("students_per_city", {}).items()]
            if city_rows:
                st.bar_chart(city_rows, x="City", y="Count")
    else:
        st.info("No students yet, so there is nothing to chart.")
