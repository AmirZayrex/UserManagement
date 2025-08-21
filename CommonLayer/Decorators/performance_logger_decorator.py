import functools
import time
from datetime import datetime
import sqlite3

from DataAccessLayer import database_name


def performance_logger(main_function):
    @functools.wraps(main_function)
    def wrapper(*args, **kwargs):
        function_name =main_function.__name__
        call_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        start_time = time.time()
        result = main_function(*args, **kwargs)
        stop_time = time.time()
        execution_time = stop_time - start_time


        with sqlite3.connect(database_name) as connection:
            cursor: sqlite3.Cursor = connection.cursor()
            cursor.execute("""
            INSERT INTO PerformanceLogger (
                            function_name,
                            execution_time,
                            call_datetime
                            )
                            
                            Values (?,?,?);""", [function_name, execution_time,call_datetime])
            connection.commit()
        return result
    return wrapper