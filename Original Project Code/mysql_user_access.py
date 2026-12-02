# -*- coding: utf-8 -*-
"""
Created on Tue Apr 15 11:43:36 2025

@author: William Zoeller, Andrew Metz, Grant Robinson
"""
try:
    import os
    import sys
except ImportError:
    raise ImportError("sys/os not installed. Please refer to documentation for installation")
   
# this was what was causing the issue - can't import modules if not in correct directory (needs to be in main, not just utils)    
def set_dir_path():
    """Used at runtime to ensure this file is run in the correct directory - 
    i.e. is run in the MySQLApp folder, not anywhere else.
    """
    sql_app_path = os.path.dirname(os.path.abspath(__file__))
    os.chdir(sql_app_path)
    print(sql_app_path, os.getcwd())
    
# attempt to create pw security - fails for some reason
try:
    import getpass
except ImportError:
    raise ImportError("Getpass not installed. Please refer to documentation for installation")

# connector module, required for db access
try:
    import mysql.connector
except ImportError:
    raise ImportError("mysql_connector.py not installed. Refer to the documentation for installation.")

# DB-File modules
set_dir_path()  

try: 
    from func_calls import mysql_summary_reports as srr, mysql_input_forms as inpf, mysql_routine_transactions as rtran, mysql_test_funcs as test
    from utils.utils import *

except ModuleNotFoundError:
    raise ModuleNotFoundError("Error: Please ensure path set to correct location. \nCurrent path: {}".format(os.path.dirname(os.path.abspath(__file__))))

    
    
# needed function, probably should import

set_dir_path()  

clear_screen()    

# hard-coded roles for users - would prefer to put these in different file:
    # db_admin, artist, collector, buyer, salesperson, gallery_owner
        # admin has full access
        # artist, collector only access their work
        # buyer only sees their purchases, available work
        # salesperson sees their sales, available work, forms for sale
        # gallery_owner sees all reports, forms: for artwork, showings, salesperson, zips
        # interviewer can access artist, collector, and artwork forms, not much else
        # potential customer (guest) otherwise, only public access
# artist, salesperson, collector, and buyer will randomly generate a name from the database for testing purposes

role_dict = {"full"         :   ["db_admin", "gallery owner", "artist", "collector", "salesperson", "buyer", "interviewer", "potential customer"],\
             "student"      :   ["artist", "collector", "salesperson", "buyer", "potential customer"],\
             "professor"    :   ["db_admin", "gallery owner", "artist", "collector", "salesperson", "buyer", "interviewer", "potential customer"]
             }

role_error = "Access Denied. Role privileges invalid. Current role: {}"
        
#yes_no_bool = {"y" : True, "n" : False, "yes" : True, "no" : False}
# =============================================================================
# establish login creds
# =============================================================================
enter_app = input("Do you want to access the database? (y/n) ").lower()
if enter_app not in ("y", "yes"):
    print("Goodbye then.")
else:
    toggle_fullscreen()
    clear_screen()
    userID = input("Please enter your username: ")
    pw = getpass.getpass("Please enter your password: ")
    clear_screen()
    
    
    if userID not in role_dict.keys():
        role = "guest" 
    else:
        attempt = 0
        role = input("What role are you accessing the database with? ")
        # if you don't have access or you don't put enter anything
        if role == "" or len(role_dict[userID]) == 0:
            role = "potential customer"
        while role not in role_dict[userID] and attempt < 3:
            role = input("Please enter a valid role: ")
            attempt += 1
    
    if attempt < 3:
        # =============================================================================
        # Attempt connection
        # =============================================================================
        try:     
            
            connection = mysql.connector.connect(host='server',
                                                 port='port',
                                                 database='db_name',
                                                 user=userID,
                                                 password=pw)
            #clear_screen()
            print(userID, "logged in as", role)
            end_session = False
            
            #x = 0
            while not end_session:# or x < 10:
                return_bool = False
            # =============================================================================
            #         Establish Specified Role - FOR TESTING ONLY
            # =============================================================================
                # # prepare for SQL statements - placed here for role testing
                # cursor = connection.cursor()   
        
                person = None
                
                # for testing, grab a random person from db, assuming that these people would have their own valid id/role/etc.
                if role in ("artist", "collector", "salesperson", "buyer", "guest"):
                    person = test.ret_rand_person(connection, role)
                    print(" \nYour given ", role, "is ", person)    
        
                user_input = input("Please pick one of the following: \n \
                type 'Forms' to access data-entry forms, \n \
                type 'Reports' to view summary reports, \n \
                type 'Transactions' for access transactions logs, \n \
                type 'Close' to close connection \n \n").lower()
                                   
                # close if too many invalid inputs
                attempt = 0
                
                while attempt < 3 and user_input not in ('forms', 'reports', 'transactions', 'close'):
                    user_input = input("Please type in a valid prompt: ").lower()
                    attempt += 1
                    
                if attempt >= 3 or user_input=='close': 
                    connection.close()
                    end_session = True
                    print("MySQL connection terminated.")
                
                if user_input == 'forms':
            # =============================================================================
            # List of Data-Entry Forms
                # 1 Artist Information Form
                # 2 Collector Information Form
                # 3 Artwork Information Form
                # 4 Sale Invoice
                # 5 Mailing List
            # =============================================================================
                     form_input = input("Accessing forms. Which input form would you like to use? \n\
                 1. Artist Information Form \n\
                 2. Collector Information Form \n\
                 3. Artwork Information Form \n\
                 4. Sale Invoice Form \n\
                 5. Mailing List \n\
                 6. Zip Information Form \n\
                 7. Salesperson Information Form \n\
                 8. Artshow Form \n\
                 9. Go back \n")
                 
                     
                     #role_dict = {"all"          :   ["db_admin", "gallery owner", "artist", "collector", "salesperson", "buyer", "guest"],\
                     attempt = 0
                     # while (type(form_input) != int and form_input not in list(range(1, 9))) and attempt < 3:
                     list_range = [str(i) for i in range(1, 10)]
                     while not form_input.isnumeric() and form_input not in list_range and attempt < 3:
                         form_input = input("Please put a number between 1 and 9: ")
                         attempt += 1
                     
                     # send user back
                     if form_input=='9': 
                         return_bool = True                    
                     
                     # else, run commands
                     elif form_input.isnumeric() and form_input in list_range:
                         form_input = int(form_input)
                         print("\n{}\n".format("-+"*30))
                         if form_input == 1:
                             # Only interviewer can add
                             inpf.artist_form(connection, role)
             
                         elif form_input == 2:
                             # Only interviewer can add
                             inpf.collector_form(connection, role)
                                                                  
                         elif form_input == 3:
                             # Only interviewer can add
                             inpf.artwork_form(connection, role)
             
                         elif form_input == 4:
                             # Only Salesperson can add
                             inpf.sale_invoice(connection, role)
                             
                         elif form_input == 5:
                             # Only owner can add
                             inpf.mailing_list(connection, role)
                             
                         elif form_input == 6:
                             # Only owner can add
                             inpf.zip_form(connection, role)
                             
                         elif form_input == 7:
                             # Only owner can add
                             inpf.salesperson_form(connection, role)
                             
                         elif form_input == 8:
                             # 
                             inpf.artshow_form(connection, role)
                                 
                 # Close conditions
                     else:
                         connection.close()
                         end_session = True
                         print("MySQL connection terminated - Too many attempts.")
                    
                elif user_input == 'reports':
            # =============================================================================
            # List of Summary Reports
                    # make sure to include date of report
                # 6 Report of Active Artists
                    # only the admin/owner should see all artists reports
                # 7 Individual Artist Sales Report
                    # only admin/owner should see any artist, specific artist can see their own report
                # 8 Collectors Summary Report 
                    # only admin/owner should see any collector
                # 9 Individual Collector Sales Report
                    # only admin/owner should see any collector, specific collector can see their own report
                # 10 Works for Sale
                    # public access
                # 11 Sales This Week
                    # only admin/owner should see any sales, salesperson sees their own sales report
                # 12 Aged/Depreciated Artwork (Artwork Held Over Six Months)
                    # only admin/owner should see this - used to contact artist
                # 13 Art Show Report
                    # public access
            # =============================================================================
                    # for now, numbers for placeholders for click-options
                    
                    report_input = input("Accessing reports. Which summary report would you like to see? Utilize the number next to the name. The following reports are available: \n\
                 1. Active Artists Report \n\
                 2. Individual Artist Report \n\
                 3. Active Collectors Report \n\
                 4. Individual Collector Report \n\
                 5. 'For Sale' Works Report \n\
                 6. Given-Period's Sales Report \n\
                 7. Individual Salesperson's Sales Report \n\
                 8. Aged Artwork Report \n\
                 9. ArtShow Report \n\
                 10. Go back \n")
                             
                 
                    #role_dict = {"all"          :   ["db_admin", "gallery owner", "artist", "collector", "salesperson", "buyer", "guest"],\
                    attempt = 0
                    # while (type(report_input) != int and report_input not in list(range(1, 9))) and attempt < 3:
                    list_range = [str(i) for i in range(1, 10)]
                    while not report_input.isnumeric() and report_input not in list_range and attempt < 3 and report_input != "10":
                        report_input = input("Please put a number between 1 and 10: ")
                        attempt += 1
                    
                    # send user back
                    if report_input=='10': 
                        return_bool = True                    
                    
                    # else, run commands
                    elif report_input.isnumeric() and report_input in list_range:
                        report_input = int(report_input)
                        print("\n{}\n".format("-+"*30))
                        if report_input == 1:
                            # owner check occurs in func, only owner can see reports for all artists
                            srr.active_artist_report(connection, role)
            
                        elif report_input == 2:
                            # only owner can see reports for all artists - must specify an artist
                            if role in ("db_admin", "gallery owner"):
                                given_artist = input("\nPlease select an artist: ")
                                attempt = 0
                                while given_artist not in retrieve_names(connection)["artist"] and attempt < 3:
                    
                                    given_artist= input("\nUh-oh, that name does not exist. Please try again. ")
                                    attempt += 1
                                    
                                if given_artist in retrieve_names(connection)["artist"]:
                                    srr.specific_artist_report(connection, given_artist, role)
                                else:
                                    print("Skipping report: No valid collector name given. \n\n")
                                    
                            # artist-specific
                            else:               
                                srr.specific_artist_report(connection, person, role)
                                
                        elif report_input == 3:
                            # owner check occurs in func, only owner can see all collectors
                            srr.full_collector_report(connection, role)
            
                        elif report_input == 4:
                            # only owner can see reports for all collectors  - must specify an collector
                            if role in ("db_admin", "gallery owner"):
                                given_collector = input("\n Please select an collector: ")
                                attempt = 0
                                while given_collector not in retrieve_names(connection)["collector"] and attempt < 3:            
                                    given_collector= input("\nUh-oh, that name does not exist. Please try again. ")
                                    attempt += 1
                                    
                                if given_collector in retrieve_names(connection)["collector"]:
                                    srr.specific_collector_report(connection, given_collector, role)
                                else:
                                    print("Skipping report: No valid collector name given. \n\n")
                                    
                            # collector-specific
                            else:
                                srr.specific_collector_report(connection, person, role)
                            
                        elif report_input == 5:
                            # public access 
                            srr.works_for_sale_report(connection)
                        
                        elif report_input == 6:
                            # required role: admin, owner - all salespeople's stuff
                            if role not in ["db_admin", "gallery owner"]:
                                print("Failed to access report: {}.".format(role_error.format(role)))
                            else:
                                given_pd = [True, False][input("\nDo you want a given week's report? (y/n): ").lower().startswith("y")]
                                srr.weekly_sales_report(connection, role, given_pd)    
                                
                        elif report_input == 7:
                            # specific for any given salesperson, so roles: admin, owner, salesperson
                            if role in ("db_admin", "gallery owner"):
                                given_pd = [True, False][input("\nDo you want a given week's report? (y/n): ").lower().startswith("y")]
                                given_person = input("\nWhat salesperson's report do you want to see: ")
                                attempt = 0
                                while given_person not in retrieve_names(connection)["salesperson"] and attempt < 3:
                                    given_person= input("\nUh-oh, that name does not exist. Please try again. ")
                                    attempt += 1
                                    
                                if given_person in retrieve_names(connection)["salesperson"]:
                                    srr.salesperson_sales_report(connection, given_person, role, given_pd)
                                else:
                                    print("Skipping report: Invalid salesperson given. \n\n")
                            
                            # if you are the salesperson, only access your stuff
                            elif role == "salesperson":
                                given_pd = [True, False][input("\nDo you want a given week's report? (y/n): ").lower().startswith("y")]
                                srr.salesperson_sales_report(connection, person, role, given_pd)
                            else:
                                print("Failed to access report: {}.".format(role_error.format(role)))
                                
                        elif report_input == 8:
                            # Only owner can check, validation in function                    
                            srr.aged_artwork_report(connection, role)
                            
                        elif report_input == 9:
                            srr.artshow_report(connection)
                            
                # Close conditions
                    else:
                        connection.close()
                        end_session = True
                        print("MySQL connection terminated - Too many attempts.")
                                    
                    
                elif user_input == 'transactions':
                # =============================================================================
                # List of Routine Transaction
                    # 14 Finding a work of art to suit a customer
                    # 15 Finding the history of a particular work of art
                # =============================================================================
                    trans_input = input("Accessing transactions. Which transaction would you like to perform? \n\
                     1. Tailored Artwork Transaction \n\
                     2. Work History Transaction \n\
                     3. Go back \n")
                     
                         
                    #role_dict = {"all"          :   ["db_admin", "gallery owner", "artist", "collector", "salesperson", "buyer", "guest"],\
                    attempt = 0
                    # while (type(form_input) != int and form_input not in list(range(1, 9))) and attempt < 3:
                    list_range = [str(i) for i in range(1, 4)]
                    while not trans_input.isnumeric() and trans_input not in list_range and attempt < 3:
                        trans_input = input("Please put a number between 1 and 3: ")
                        attempt += 1
                        
                    # send user back
                    if trans_input=='3': 
                            return_bool = True                    
                         
                    # else, run commands
                    elif trans_input.isnumeric() and trans_input in list_range:
                        trans_input = int(trans_input)
                        print("\n{}\n".format("-+"*30))
                            
                        if trans_input == 1: 
                                                
                            rtran.work_finder(connection)
                 
                        elif trans_input == 2:
                            rtran.work_history(connection)
                                     
                     # Close conditions
                    else:
                        connection.close()
                        end_session = True
                        print("MySQL connection terminated - Too many attempts.")
                
                # else:
                # =============================================================================
                # Documentation/Close Connection
                # =============================================================================
               
                # if you close connection, you don't wanna check something else out
                # alternatively, if 'go back selected', don't display message
                if end_session != True and return_bool != True:
                    end_input = input("Would you like to check something else out? (y/n): ")   
                    if end_input.lower() != "y":
                        end_session = True
                    print("\n\n\n")
                    
        # ============================================================================= 
        # throw error if incorrect creds
        # =============================================================================
        except mysql.connector.Error as error:
            print("Failed to establish connection: {}".format(error))
            toggle_fullscreen()
        
        # End connection, terminate program
        finally:
            if connection.is_connected():
                connection.close()
                print("MySQL connection is closed")
            toggle_fullscreen()
    else:
        print("Connection terminated.") 
        toggle_fullscreen()
                   