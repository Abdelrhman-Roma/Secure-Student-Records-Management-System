try:
    from ..database import execute_query
except ImportError:
    from database import execute_query  # bn3ml reuse lel existing database


def submit_role_request(user_id, requested_role):
    return execute_query(
        "EXEC dbo.SubmitRoleRequest ?, ?", # bn3ml call lel stored procedure elly 3mlna fe el database
        (user_id, requested_role)
    )


def review_role_request(request_id, admin_id, decision):
    return execute_query(
        "EXEC dbo.ReviewRoleRequest ?, ?, ?", # bn3ml call lel stored procedure elly 3mlna fe el database
        (request_id, admin_id, decision)
    )