"""
Gunicorn configuration for Premier League Match Prediction Application
Production-ready WSGI server configuration
"""

import os
import multiprocessing
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# =============================================================================
# SERVER SOCKET
# =============================================================================

# The socket to bind
bind = f"{os.environ.get('HOST', '0.0.0.0')}:{os.environ.get('PORT', '8000')}"

# The maximum number of pending connections
backlog = int(os.environ.get('BACKLOG', '2048'))

# =============================================================================
# WORKER PROCESSES
# =============================================================================

# The number of worker processes for handling requests
workers = int(os.environ.get('WORKERS', multiprocessing.cpu_count() * 2 + 1))

# The type of workers to run
worker_class = os.environ.get('WORKER_CLASS', 'sync')

# The maximum number of simultaneous clients per worker
worker_connections = int(os.environ.get('WORKER_CONNECTIONS', '1000'))

# Workers silent for more than this many seconds are killed and restarted
timeout = int(os.environ.get('TIMEOUT', '120'))

# The maximum number of requests a worker will process before restarting
max_requests = int(os.environ.get('MAX_REQUESTS', '1000'))

# Randomize max_requests to avoid all workers restarting at the same time
max_requests_jitter = int(os.environ.get('MAX_REQUESTS_JITTER', '100'))

# =============================================================================
# SECURITY
# =============================================================================

# Limit the allowed size of an HTTP request header field
limit_request_field_size = int(os.environ.get('LIMIT_REQUEST_FIELD_SIZE', '4094'))

# Limit the number of HTTP request header fields
limit_request_fields = int(os.environ.get('LIMIT_REQUEST_FIELDS', '100'))

# Limit the allowed size of an HTTP request line
limit_request_line = int(os.environ.get('LIMIT_REQUEST_LINE', '4094'))

# =============================================================================
# LOGGING
# =============================================================================

# The access log file to write to
accesslog = os.environ.get('ACCESS_LOG', 'logs/gunicorn_access.log')

# The error log file to write to
errorlog = os.environ.get('ERROR_LOG', 'logs/gunicorn_error.log')

# The granularity of access log outputs
access_log_format = os.environ.get('ACCESS_LOG_FORMAT', 
    '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s')

# The log level for the error log
loglevel = os.environ.get('LOG_LEVEL', 'info').lower()

# Disable redirect access logs to syslog
disable_redirect_access_to_syslog = True

# =============================================================================
# PROCESS NAMING
# =============================================================================

# A base to use with setproctitle for process naming
proc_name = 'premier_league_predictor'

# =============================================================================
# SERVER MECHANICS
# =============================================================================

# Daemonize the Gunicorn process
daemon = os.environ.get('DAEMON', 'False').lower() == 'true'

# The path to a pid file to write
pidfile = os.environ.get('PIDFILE', 'logs/gunicorn.pid')

# A directory to store temporary request data when requests are read
tmp_upload_dir = os.environ.get('TMP_UPLOAD_DIR', '/tmp')

# =============================================================================
# SSL
# =============================================================================

# SSL keyfile path (if using HTTPS)
keyfile = os.environ.get('SSL_KEYFILE')

# SSL certificate file path (if using HTTPS)
certfile = os.environ.get('SSL_CERTFILE')

# =============================================================================
# APPLICATION
# =============================================================================

# The Python module and variable name for the WSGI application
wsgi_module = 'app:app'

# =============================================================================
# HOOKS
# =============================================================================

def on_starting(server):
    """Called just before the master process is initialized"""
    server.log.info("Starting Premier League Match Prediction Application")
    
    # Ensure log directory exists
    log_dir = 'logs'
    os.makedirs(log_dir, exist_ok=True)


def on_reload(server):
    """Called to recycle workers during a reload via SIGHUP"""
    server.log.info("Reloading Premier League Match Prediction Application")


def when_ready(server):
    """Called just after the server is started"""
    server.log.info(f"Server is ready. Listening on: {server.address}")
    server.log.info(f"Using {server.num_workers} worker processes")


def worker_int(worker):
    """Called just after a worker exited on SIGINT or SIGQUIT"""
    worker.log.info(f"Worker {worker.pid} received INT or QUIT signal")


def pre_fork(server, worker):
    """Called just before a worker is forked"""
    server.log.info(f"Worker {worker.pid} is being forked")


def post_fork(server, worker):
    """Called just after a worker has been forked"""
    server.log.info(f"Worker {worker.pid} has been forked")


def post_worker_init(worker):
    """Called just after a worker has initialized the application"""
    worker.log.info(f"Worker {worker.pid} initialized successfully")


def worker_abort(worker):
    """Called when a worker received the SIGABRT signal"""
    worker.log.info(f"Worker {worker.pid} received SIGABRT signal")


def pre_exec(server):
    """Called just before a new master process is forked"""
    server.log.info("Forking new master process")


def pre_request(worker, req):
    """Called just before a worker processes the request"""
    worker.log.debug(f"Processing request: {req.method} {req.path}")


def post_request(worker, req, environ, resp):
    """Called after a worker processes the request"""
    worker.log.debug(f"Completed request: {req.method} {req.path} - {resp.status}")


def child_exit(server, worker):
    """Called just after a worker has been reaped"""
    server.log.info(f"Worker {worker.pid} has exited")


def worker_exit(server, worker):
    """Called just after a worker has been reaped"""
    server.log.info(f"Worker {worker.pid} is exiting")


def nworkers_changed(server, new_value, old_value):
    """Called just after num_workers has been changed"""
    server.log.info(f"Number of workers changed from {old_value} to {new_value}")


def on_exit(server):
    """Called just before exiting"""
    server.log.info("Premier League Match Prediction Application is shutting down")


# =============================================================================
# DEVELOPMENT SETTINGS
# =============================================================================

# Reload the application when source code changes (development only)
reload = os.environ.get('RELOAD', 'False').lower() == 'true'

# Additional directories to watch for changes (development only)
reload_extra_files = []
if reload:
    reload_extra_files = [
        'app.py',
        'config.py',
        'logging_config.py',
        'utils/',
        'templates/',
        'static/'
    ]

# =============================================================================
# PERFORMANCE TUNING
# =============================================================================

# Preload application code before worker processes are forked
preload_app = os.environ.get('PRELOAD_APP', 'True').lower() == 'true'

# Enable keep-alive connections
keepalive = int(os.environ.get('KEEPALIVE', '2'))

# =============================================================================
# MONITORING
# =============================================================================

# Enable stats collection
enable_stdio_inheritance = True

# Capture output from stdout/stderr and redirect to log files
capture_output = True