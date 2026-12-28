import os

from flask import Flask, render_template, request
from sqlalchemy import create_engine, text


app = Flask(__name__)
database_url = os.environ.get(
    "SMART_CAR_DATABASE_URL",
    "postgresql+psycopg2://postgres@localhost:5432/smart_car",
)
engine = create_engine(database_url, pool_pre_ping=True)


@app.get("/")
def dashboard():
    with engine.connect() as connection:
        stats = connection.execute(text("""
            SELECT COUNT(*) FILTER (WHERE status = 'available') AS available,
                   COUNT(*) FILTER (WHERE condition = 'new') AS new_vehicles,
                   COUNT(*) FILTER (WHERE condition = 'used') AS used_vehicles
              FROM vehicle
        """)).mappings().one()
        revenue = connection.execute(text("""
            SELECT COALESCE(SUM(amount), 0)
              FROM sale
             WHERE sale_date >= date_trunc('month', CURRENT_DATE)
        """)).scalar_one()
        recent_sales = connection.execute(text("""
            SELECT s.sale_date, s.amount, v.brand, v.model
              FROM sale s
              JOIN vehicle v ON v.vehicle_id = s.vehicle_id
             ORDER BY s.sale_date DESC
             LIMIT 5
        """)).mappings().all()

    return render_template(
        "dashboard.html",
        stats=stats,
        monthly_revenue=revenue,
        recent_sales=recent_sales,
    )


@app.get("/vehicles")
def vehicles():
    search = request.args.get("q", "").strip()
    status = request.args.get("status", "").strip()
    condition = request.args.get("condition", "").strip()
    filters = []
    params = {}

    if search:
        filters.append("(brand ILIKE :search OR model ILIKE :search)")
        params["search"] = f"%{search}%"
    if status in {"available", "reserved", "sold"}:
        filters.append("status = :status")
        params["status"] = status
    if condition in {"new", "used"}:
        filters.append("condition = :condition")
        params["condition"] = condition

    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""
    query = text(f"""
        SELECT vehicle_id, brand, model, year, price, color,
               mileage, condition, status
          FROM vehicle
          {where_clause}
         ORDER BY status, brand, model, year DESC
         LIMIT 500
    """)

    with engine.connect() as connection:
        inventory = connection.execute(query, params).mappings().all()

    return render_template(
        "vehicles.html",
        vehicles=inventory,
        search=search,
        selected_status=status,
        selected_condition=condition,
    )


if __name__ == "__main__":
    app.run()
