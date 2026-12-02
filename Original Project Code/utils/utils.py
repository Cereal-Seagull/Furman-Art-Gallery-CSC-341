# -*- coding: utf-8 -*-
"""
Created on Fri Apr 25 12:06:54 2025

@author: Cerea
"""
# os modules to control console layer, clear_screen, etc.
#import os
#import IPython
import time
try:
    import os
    #import sys
    import IPython
except ImportError:
    raise ImportError("sys/os/IPython not installed. Please refer to documentation for installation")

try:
    import mysql.connector
except ImportError:
    raise ImportError("mysql_connector.py not installed. Refer to the documentation for installation.")
# used for maximizing the IPython console
try:
    import pyautogui
except ImportError:
    raise ImportError("pyautogui is not installed. Refer to the documentation for installation.")

def set_dir_path():
    """Used at runtime to ensure this file is run in the correct directory - 
    i.e. is run in the MySQLApp folder, not anywhere else.
    """
    sql_app_path = os.path.dirname(os.path.abspath(__file__))
    os.chdir(sql_app_path)
    print(sql_app_path, os.getcwd())
    
def clear_screen():
    ipython = IPython.get_ipython()
    if ipython:
        ipython.run_line_magic("clear", "")
    else:
        os.system("cls" if os.name == "nt" else "clear")
 
def toggle_fullscreen():
    """Using pyautogui, toggle fullscreening of the IPython console,
    so user doesn't have to manually press cntrl+alt+shitf+m
    """
    time.sleep(0.2)  # slight delay so the GUI is ready
    pyautogui.hotkey('ctrl', 'alt', 'shift', 'm')
    time.sleep(0.2)  # another slight delay after toggle
    
# def toggle_fs():
#     """Using qtpy, toggle a sense of fullscreening the IPython console,
#     so user doesn't have to manually press cntrl+alt+shitf+m
#     """
#     app = QtWidgets.QApplication.instance()
#     main = app.activeWindow()
    
#     dock_wgts = main.findChildren(QtWidgets.QDockWidget)
    
#     console_dock = None
#     other_docks = []
    
#     for dock in dock_wgts:
#         if "Console" in dock.windowTitle():
#             console_dock = dock
#         else:
#             other_docks.append(dock)
    
#     if console_dock == None:
#         print("Error: Console not found.")
#         return
    
#     if all(not dock.isVisible() for dock in other_docks):
#         # unhide docks that already hidden
#         for dock in other_docks:
#             dock.show()
#     else:
#         # or hide other panels if unhidden
#         for dock in other_docks:
#            dock.hide()
        
      
def retrieve_names(connection):
    """Retrieves the names of all 'people' in the database;
    Used to ensure only valid names are requested from the reports.
    POTENTIAL SECURITY THREAT
    """
    # create cursor to run sql cmds
    cursor = connection.cursor()
    
    # Gather names from all person tables
    
    art_test_name_query = """
            SELECT
                CONCAT(firstName, " ", lastName)
            FROM Artist;
            """

    col_test_name_query = """
            SELECT
                CONCAT(firstName, " ", lastName)
            FROM Collector;
            """
            
    buy_test_name_query = """
            SELECT
                CONCAT(firstName, " ", lastName)
            FROM Buyer;
            """

    sp_test_name_query = """
            SELECT
                CONCAT(firstName, " ", lastName)
            FROM Salesperson;
            """
            
    pot_cust_test_name_query = """
            SELECT
                CONCAT(firstName, " ", lastName)
            FROM PotentialCustomer;
            """
            
    cursor.execute(art_test_name_query)
    art_name = cursor.fetchall()
    #print("art record: ", art_name, "\n")
    name_dict = {}
        
    cursor.execute(col_test_name_query)
    col_name = cursor.fetchall()
    #print("sp record: ", col_name, "\n")
    
    cursor.execute(buy_test_name_query)
    buy_name = cursor.fetchall()
    #print("sp record: ", buy_name, "\n")
    
    cursor.execute(sp_test_name_query)
    sp_name = cursor.fetchall()
    #print("sp record: ", sp_name, "\n")
    
    cursor.execute(pot_cust_test_name_query)
    pot_cust_name = cursor.fetchall()
    #print("sp record: ", pot_cust_name, "\n")
   
    name_dict["artist"] = [x[0] for x in art_name]     
    name_dict["collector"] = [x[0] for x in col_name]     
    name_dict["buyer"] = [x[0] for x in buy_name]     
    name_dict["salesperson"] = [x[0] for x in sp_name]     
    name_dict["pot_cust"] = [x[0] for x in pot_cust_name]  
    
    return name_dict  
    
def check_person(connection, person, role):
    """Checks if a given person is in the given role, to ensure table data isn't blank
    because there wasn't an existing person in the given role.
    While itself doesn't connect to DB, passes cursor to retrieve_names(), which directly connects to DB
    """
    names = retrieve_names(connection)
    return person in names[role]

def zip_check(connection, zipcode, city=None, state=None): #docstring unfinished
    """
    """
    if len(zipcode) != 5:
        return False
    
    try:
        #Check whether the zip, city, and state are already a combination in the Zips table 
        cursor = connection.cursor()
        param = (zipcode,)
        check_zip_sql = """
                    SELECT 
                        COUNT(*) 
                    FROM Zips 
                        WHERE zip = %s 
                        """
        if city != None:
            check_zip_sql += """AND city=%s"""
            param += (city,)
        
        if state != None:
            check_zip_sql += """AND state=%s"""
            param += (state,)
            
        cursor.execute(check_zip_sql, param)
        zip_exists = cursor.fetchone()[0]

    except mysql.connector.Error as error:
        print("Failed to read from MySQL table: {}".format(error))
    
    # return True if zip exists, False otherwise
    return zip_exists != 0
    
def artwork_check(connection, artwork_title, artist_fname=None, artist_lname=None): # docstring unfinished
    """
    """
    if artwork_title == "":
        return False
    
    try:
        #Check whether the artwork in Artwork table, using title, artists name (in place of Id)
        cursor = connection.cursor()
        param = (artwork_title, )
        check_artwork_sql = """
                    SELECT 
                        COUNT(*)
                    FROM Artwork aw, Artist a
                        WHERE aw.artistId=a.ArtistId
                        
                        AND aw.workTitle = %s 
                        """
        if artist_fname != None:
            check_artwork_sql += """AND a.firstName = %s """
            param += artist_fname
            
        if artist_lname != None:
            check_artwork_sql += """AND a.lastName = %s"""
            param += artist_lname
            
        check_artwork_sql += ";"
        cursor.execute(check_artwork_sql, param)
        aw_exists = cursor.fetchone()[0]
    
    except mysql.connector.Error as error:
        print("Failed to read from MySQL table: {}".format(error))
    
    # return True if artwork exists, False otherwise
    return aw_exists != 0

def collector_check(connection, ssn): # docstring unfinished
    """
    """
    if len(ssn) != 9:
        print("Invalid SSN length.")
        return False
    try:
        #Check whether the collector already in COLLECTOR table, using their SSN
        cursor = connection.cursor()
        check_collector_sql = """
                    SELECT 
                        COUNT(socialSecurityNumber)
                    FROM Collector c
                        WHERE c.socialSecurityNumber = %s
                        """
        cursor.execute(check_collector_sql, (ssn, ))
        col_exists = cursor.fetchone()[0]
    
    except mysql.connector.Error as error:
        print("Failed to read from MySQL table: {}".format(error))
    
    # return True if collector_ssn exists, False otherwise
    return col_exists != 0

def pot_cust_check(connection, first, last, area_code="", phone=""):
    """ """
    if len(first) == 0 and len(last) == 0:
        return False
    
    try:
        #Check whether the artwork in Artwork table, using title, artists name (in place of Id)
        cursor = connection.cursor()
        param = (first, last,)
        check_pc_sql = """
                    SELECT 
                        COUNT(*)
                    FROM Potential Customer pc
                        WHERE pc.firstName=%s
                        AND pc.lastName=%s;
                        """
        if area_code != "":
            check_pc_sql += """AND pc.areaCode=%s"""
            param += area_code
        if phone != "":
            check_pc_sql += """AND pc.telephoneNumber=%s"""
            param += phone
        cursor.execute(check_pc_sql, param)
        pc_exists = cursor.fetchone()[0]
    
    except mysql.connector.Error as error:
        print("Failed to read from MySQL table: {}".format(error))
    
    # return True if artwork exists, False otherwise
    return pc_exists != 0

def name_authent(connection, input_fname, input_lname, role):
    """Feckin tired of manually checking names and shiz, how bout a function?
    """
    attempt = 0
    input_name = input_fname.strip(" ") + " " + input_lname.strip(" ")
    while input_name not in retrieve_names(connection)[role] and attempt < 3:
        input_fname = input("Please input a valid first name: ")
        input_lname = input("Please input a valid last name: ")
        input_name = input_fname.strip(" ") + " " + input_lname.strip(" ")
        attempt += 1
        
    if attempt >= 3 and input_name not in retrieve_names(connection)[role]:
        print("Error - Name not found")
        return "Failed Authentication"
    return [input_name, input_fname, input_lname]
    
def zip_authent(connection, zipcode, city, state): # docstring unfinished
    """ 
    """
    is_actual_zip = zip_check(connection, zipcode, city, state)
    attempt = 0
    while not is_actual_zip and attempt < 3:
        print("Oops, seems we couldn't find this zip in the database. \n")
        zipcode =   input("Please input a valid zip for the art: ")
        city =      input("Please input a valid city for the art: ")
        state =     input("Please input a valid state for the art: ")
        is_actual_zip = zip_check(connection, zipcode, city, state)
        attempt += 1
        
    if attempt >= 3 and not is_actual_zip :
        print("Input form canceled - Invalid zip.")
        return "Failed Authentication"
    return zipcode, city, state
    
def address_construct(street="", city="", state="", zip_code=""): #docstring unfinished
    """
    """
        
    # construct address so no null values appear
    address = ""
    if street != "":
        address += street
    if city != "":
        if address != "":
           address += ", "
        address += city
        
    if state != "":
        if address != "":
            address += ", "
        address += state
        
    if address != "" and zip_code != "":
        address += ", " 
    address += zip_code
    return address

def artshow_check(connection, title):
    """
    """
    try:
        #Check whether the title is already in the Artshow table 
        cursor = connection.cursor()
        param = (title,)
        check_artwork_sql = """
                    SELECT 
                        COUNT(*) 
                    FROM ArtShow 
                        WHERE showTitle = %s
                        """
                        
        cursor.execute(check_artwork_sql, param)
        show_exists = cursor.fetchone()[0]

    except mysql.connector.Error as error:
        print("Failed to read from MySQL table: {}".format(error))
    
    return show_exists != 0
    
def artshow_authent(connection, title): #docstring unfinished
    """
    """
    
    show_exists = artshow_check(connection, title) 
    attempt = 0
    while show_exists and attempt < 3:
        print("Oops, seems this show title already exists in the database. \n")
        title =   input("Please input a valid title for the art: ")
        show_exists = artshow_check(connection, title) 
        attempt += 1
        
    if attempt >= 3 and not show_exists :
        print("Input form canceled - Invalid Title.")
        return "Failed Authentication"
    
    return title
    
def ssn_check(connection, ssn, role):
    """ """
    if len(ssn) != 9:
        print("Invalid SSN length.")
        return False
    
    role = role.lower()
    try:
        #Check whether the collector already in COLLECTOR table, using their SSN
        cursor = connection.cursor()
        if role == "artist":
            check_snn_sql = """
                        SELECT 
                            COUNT(*)
                        FROM Artist
                            WHERE socialSecurityNumber = %s;
                            """
        elif role == "collector":
            check_snn_sql = """
                        SELECT 
                            COUNT(*)
                        FROM Collector
                            WHERE socialSecurityNumber = %s;
                            """
        elif role == "salesperson":
            check_snn_sql = """
                        SELECT 
                            COUNT(*)
                        FROM Salesperson
                            WHERE socialSecurityNumber = %s;
                            """                   
        cursor.execute(check_snn_sql, (ssn,))
        ssn_exists = cursor.fetchone()[0]
    
    except mysql.connector.Error as error:
        print("Failed to read from MySQL table: {}".format(error))
    
    # return True if collector_ssn exists, False otherwise
    else:
        return ssn_exists != 0
    
def ssn_authent(connection, ssn, role):
    """ """
    ssn_exists = ssn_check(connection, ssn, role) 
    attempt = 0
    while ssn_exists and attempt < 3:
        print("Oops, seems this SSN already exists in the database. \n")
        ssn =   input("Please input a valid SSN: ")
        ssn_exists = ssn_check(connection, ssn, role) 
        attempt += 1
        
    if attempt >= 3 and not ssn_exists :
        print("Input form canceled - Invalid SSN.")
        return "Failed Authentication"
    
    return ssn