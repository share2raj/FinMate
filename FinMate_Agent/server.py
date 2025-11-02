import asyncio
import json
import logging
import os
from decimal import Decimal
from datetime import date, datetime
import mysql.connector
from mysql.connector import Error as MySQLError

class CustomJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        elif isinstance(obj, (date, datetime)):
            return obj.isoformat()
        return super().default(obj)
import mcp.server.stdio
from dotenv import load_dotenv

from google.adk.tools.function_tool import FunctionTool
from google.adk.tools.mcp_tool.conversion_utils import adk_to_mcp_tool_type
from mcp import types as mcp_types
from mcp.server.lowlevel import NotificationOptions, Server
from mcp.server.models import InitializationOptions

# -------------------------------------------------------------------
# Basic Setup
# -------------------------------------------------------------------
load_dotenv()

LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), "finmate_mcp_server.log")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(message)s",
    handlers=[logging.FileHandler(LOG_FILE_PATH, mode="w")],
)

MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", "root"),
    "database": os.getenv("MYSQL_DATABASE", "finmate_db"),
    "auth_plugin": "mysql_native_password",
    "connection_timeout": 60,       # prevents timeout on slow DB startup
    "raise_on_warnings": True,      # makes MySQL errors more visible
    "autocommit": True  
}


def get_db_connection():
    """Establish and return a MySQL connection."""
    return mysql.connector.connect(**MYSQL_CONFIG)


# -------------------------------------------------------------------
# FinMate-Specific Database Functions
# -------------------------------------------------------------------

def list_all_goals(user_id: int):
    """List all financial goals for a given user."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT goal_id, goal_name, goal_amount, current_value, target_date, category, status
            FROM goals
            WHERE user_id = %s
            ORDER BY created_at DESC;
        """, (user_id,))
        goals = cursor.fetchall()
        conn.close()
        return {"success": True, "goals": goals}
    except Exception as e:
        import traceback, logging
        logging.error("Error in list_all_goals: %s\n%s", str(e), traceback.format_exc())
        return {"error": f"Exception in list_all_goals: {str(e)}"}


def get_goal_progress(user_id: int, goal_id: int):
    """Get progress of a specific goal including forecast based on monthly contribution."""
    import math
    from datetime import datetime
    import logging, traceback

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Include monthly_contribution column for forecast logic
        query = """
            SELECT 
                g.goal_name,
                g.goal_amount,
                g.current_value,
                g.monthly_contribution,
                ROUND((g.current_value / g.goal_amount) * 100, 2) AS progress_percent,
                g.target_date,
                g.status
            FROM goals g
            WHERE g.user_id = %s AND g.goal_id = %s;
        """
        cursor.execute(query, (user_id, goal_id))
        goal = cursor.fetchone()
        conn.close()

        if not goal:
            return {"success": False, "message": "Goal not found."}

        # Base response (existing behavior)
        response = {"success": True, "goal_progress": goal}

        # --- Add forecast logic if monthly_contribution exists ---
        monthly_contribution = float(goal.get("monthly_contribution") or 0)
        if monthly_contribution > 0:
            goal_name = goal["goal_name"]
            goal_amount = float(goal["goal_amount"])
            current_value = float(goal["current_value"])
            target_date = goal["target_date"]

            today = datetime.today()
            months_left = max(1, (target_date.year - today.year) * 12 + (target_date.month - today.month))
            remaining_amount = goal_amount - current_value

            if remaining_amount <= 0:
                forecast_msg = f"🎉 Congratulations! You've already achieved your goal '{goal_name}'."
                status = "completed"
                months_needed = 0
            else:
                months_needed = math.ceil(remaining_amount / monthly_contribution)
                status = "on track" if months_needed <= months_left else "behind schedule"

                forecast_msg = (
                    f"At your current monthly saving of ₹{monthly_contribution:,.0f}, "
                    f"you’ll reach your goal in about {months_needed} months."
                )

                if status == "on track":
                    forecast_msg += f" 🎯 You’re on track to achieve it by {target_date}."
                else:
                    forecast_msg += (
                        f" ⏳ You’ll need around {months_needed - months_left} extra months beyond {target_date}. "
                        "Consider increasing your monthly contribution."
                    )

            # Attach forecast to response
            response["goal_progress"]["forecast"] = {
                "monthly_contribution": monthly_contribution,
                "months_left": months_left,
                "months_needed": months_needed,
                "status": status,
                "forecast_message": forecast_msg
            }

        logging.info(f"Returning goal progress with forecast: {response}")
        return response

    except Exception as e:
        logging.error("Error in get_goal_progress: %s\n%s", str(e), traceback.format_exc())
        return {"error": f"Exception in get_goal_progress: {str(e)}"}


def list_investments(user_id: int):
    """List all investments belonging to a user."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT investment_id, investment_name, investment_type, invested_amount,
                   current_value, risk_level, start_date
            FROM investments
            WHERE user_id = %s
            ORDER BY start_date DESC;
        """, (user_id,))
        investments = cursor.fetchall()
        conn.close()
        return {"success": True, "investments": investments}
    except Exception as e:
        import traceback, logging
        logging.error("Error in list_investments: %s\n%s", str(e), traceback.format_exc())
        return {"error": f"Exception in list_investments: {str(e)}"}


def get_investments_for_goal(goal_id: int):
    """Fetch investments linked to a specific goal and their allocation percentages."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT 
                i.investment_name,
                i.investment_type,
                i.current_value,
                a.allocation_percentage
            FROM goal_investment_allocation a
            JOIN investments i ON a.investment_id = i.investment_id
            WHERE a.goal_id = %s;
        """, (goal_id,))
        allocations = cursor.fetchall()
        conn.close()
        return {"success": True, "allocations": allocations}
    except Exception as e:
        import traceback, logging
        logging.error("Error in get_investments_for_goal: %s\n%s", str(e), traceback.format_exc())
        return {"error": f"Exception in get_investments_for_goal: {str(e)}"}


def get_goal_summary(user_id: int):
    """Summarize all goals and overall investment progress for the user."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT 
            goal_name,
            goal_amount,
            current_value,
            ROUND((current_value / goal_amount) * 100, 2) AS progress_percent
        FROM goals
        WHERE user_id = %s;
    """, (user_id,))
    summary = cursor.fetchall()
    conn.close()
    return {"success": True, "summary": summary}


# -------------------------------------------------------------------
# MCP Server Setup
# -------------------------------------------------------------------

app = Server("finmate-mcp-server")

ADK_TOOLS = {
    "list_all_goals": FunctionTool(func=list_all_goals),
    "get_goal_progress": FunctionTool(func=get_goal_progress),
    "list_investments": FunctionTool(func=list_investments),
    "get_investments_for_goal": FunctionTool(func=get_investments_for_goal),
    "get_goal_summary": FunctionTool(func=get_goal_summary),
}


@app.list_tools()
async def list_mcp_tools() -> list[mcp_types.Tool]:
    """List all tools available to the FinMate MCP server."""
    tools_list = []
    for tool_name, adk_tool in ADK_TOOLS.items():
        adk_tool.name = tool_name
        mcp_tool = adk_to_mcp_tool_type(adk_tool)
        tools_list.append(mcp_tool)
    logging.info(f"Exposed tools: {[t.name for t in tools_list]}")
    return tools_list


@app.call_tool()
async def call_mcp_tool(name: str, arguments: dict) -> list[mcp_types.TextContent]:
    """Execute an MCP tool call."""
    if name not in ADK_TOOLS:
        error = {"success": False, "message": f"Tool '{name}' not implemented."}
        return [mcp_types.TextContent(type="text", text=json.dumps(error))]

    tool = ADK_TOOLS[name]
    try:
        response = await tool.run_async(args=arguments, tool_context=None)
        return [mcp_types.TextContent(type="text", text=json.dumps(response, indent=2, cls=CustomJSONEncoder))]
    except Exception as e:
        logging.error(f"Error executing tool '{name}': {e}", exc_info=True)
        error = {"success": False, "message": str(e)}
        return [mcp_types.TextContent(type="text", text=json.dumps(error))]


# -------------------------------------------------------------------
# MCP Server Runner
# -------------------------------------------------------------------

async def run_mcp_stdio_server():
    """Run MCP server over stdio."""
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name=app.name,
                server_version="1.0.0",
                capabilities=app.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={}  # 👈 Add this argument
                ),
            ),
        )


if __name__ == "__main__":
    logging.info("Launching FinMate MCP Server...")
    try:
        asyncio.run(run_mcp_stdio_server())
    except KeyboardInterrupt:
        logging.info("FinMate MCP Server stopped manually.")
    except Exception as e:
        logging.critical(f"Unhandled server error: {e}", exc_info=True)
