# -*- coding: utf-8 -*-
"""
Created on Tue Apr 15 12:05:58 2025

@author: Andrew Metz, William Zoeller
"""
# everything from sale onwards is untested
close_var = "CLOSE"
try:
    import mysql.connector
except ImportError:
    raise ImportError("mysql_connector.py not installed. Refer to the documentation for installation.")
        
try:
    from datetime import datetime
except ImportError:
    raise ImportError("datetime not installed. Refer to the documentation for installation.")

from utils.utils import zip_check, artwork_check, collector_check, name_authent, zip_authent, ssn_authent, address_construct, artshow_authent

role_error = "Access Denied. Role privileges invalid. Current role: {}"

# 1 Artist Information Form - here: 1
def artist_form(connection, role): #docstring unfinished
    """
    """
    # add role authentication - Interviewer/Clerk?
    if role not in ["db_admin", "interviewer"]:
        print("Failed to access report: {}.".format(role_error.format(role)))
        return 

    print("Welcome to the Artist Form! Please enter/answer the following values/questions:")

    #Checks whether the artist has been interviewed by the gallery and filters out invalid inputs
    bool_interview = input("Has this artist been interviewed yet? Please input (y/n): ").lower()

    attempt = 0
    while bool_interview not in ("yes", "y", "no", "n") and attempt < 3:
        bool_interview = input("Invalid input. Please type (y/n): ").lower()
        attempt += 1

    if bool_interview in ("yes", "y"):
        int_date = input("When was the artist's interview held? Please use yyyy-mm-dd format: ")
        interviewer = input("Interviewer's last name: ")

    else:
        int_date = "NULL"
        interviewer = "NULL"
    
    # ----
    
    attempt = 0
    #Information about the artist
    artist_fname =  input("Artist's first name: ")
    while artist_fname == "" and attempt < 3:
        artist_fname = input("Please input a valid first name: ")
        attempt += 1
        
    if attempt >= 3 and artist_fname == "":
        print("Fine, no form then >:(")
        return close_var
       
    # ----
    
    artist_lname =  input("Artist's last name: ")
    
    attempt = 0
    while artist_lname == "" and attempt < 3:
        artist_lname = input("Please input a valid last name: ")
        attempt += 1
    
    if attempt >= 3 and artist_lname == "":
        print("Fine, no form then >:(")
        return close_var
    # ----
    
    attempt = 0
    
    street =        input("Artist's home street (can be null): ")
    city =          input("Artist's home city (can be null): ")
    state =         input("Artist's home state. Please input the state's two-letter name, such as \"GA\" (can be null): ")
    zipcode =       input("Artist's zip code: ")
    is_actual_zip = zip_check(connection, zipcode)#, city, state)
    while (not is_actual_zip or zipcode == "")and attempt < 3:
        print("Oops, seems we couldn't find this zip in the database. \n")
        zipcode =   input("Please input a valid zip for the art: ")
        
        # city =      input("Please input a valid city for the art: ")
        # state =     input("Please input a valid state for the art: ")
        is_actual_zip = zip_check(connection, zipcode)#, city, state)
        attempt += 1
        
    # specifically, invalid zip after 3 attempts - if after 3 attempts valid, should run
    if attempt >= 3 and (not is_actual_zip or zipcode=="") :
        print("Input form canceled - Invalid zip.")
        return close_var
    
    # ----

    area_code =     input("Artist's area code (can be null): ")
    area_code = "NULL" if area_code=="" else area_code
    
    phone_no =      input("Artist's phone number (can be null): ")
    phone_no = "NULL" if phone_no=="" else phone_no
    
    # ----

    ssn =           input("Artist's Social Security Number (can be null): ")
    new_ssn = ssn_authent(connection, ssn, "artist")
    if new_ssn == "Failed Authentication":
        print("Oops, let's set it null for now.")
        ssn = "NULL"
    else:
        ssn = new_ssn
    
    # ----
    
    us_type =       input("Artist's usual type (can be null): ")
    us_type = "NULL" if us_type == "" else us_type
    us_medium =     input("Artist's usual medium (can be null): ")
    us_medium = "NULL" if us_medium == "" else us_medium
    us_style =      input("Artist's usual style (can be null): ")
    us_style = "NULL" if us_style == "" else us_style

    try:
        cursor = connection.cursor()  

        # Checks the zipcode, city, and state with the Zips table
        # zip_check(zipcode, city, state)
        
        # if not zip_check:
        #     print("Error: Zip not found ")
        #     return
        
        #Inserts the information into the Artist table
        sql_form = """
                    INSERT INTO Artist 
                        (firstName, lastName, interviewDate, interviewerName, areaCode, telephoneNumber, street, zip, salesLastYear, salesYearToDate, socialSecurityNumber, usualMedium, usualStyle, usualType)
                    VALUES 
                        (%s, %s, %s, %s, %s, %s, %s, %s, NULL, NULL, %s, %s, %s, %s)
                   """
        cursor.execute(sql_form, (artist_fname, artist_lname, int_date, interviewer, area_code, phone_no, street, zipcode, ssn, us_medium, us_style, us_type, ))
        
        # flush cursor and close
        cursor.fetchall()
        cursor.close()
        
        # construct address so null values appear
        address = address_construct(street, city, state, zipcode)
        if area_code == "NULL" and phone_no == "NULL":
            phone = "NULL"
        elif area_code == "NULL" and phone_no != "NULL":
            phone = "???" + phone_no
        elif area_code != "NULL" and phone_no == "NULL":
            phone = area_code + "???????"
            
        else:
            phone = area_code + phone_no
            
        print("\n\n\n\n\n")
        # verify that 
        print(" Artist Name: ", artist_fname, artist_lname, "\n",\
              "Interview Date: ", int_date, "\n",\
              "Interviewer Last Name: ", interviewer, "\n",\
              "Artist Phone #: ", phone, "\n",\
              "Artist's Address: ", address, "\n",\
              "Artist's SSN: ", ssn, "\n",\
              "Usual Medium, Style, Type: ", us_medium, ", ", us_style, ", ", us_type, "\n")
        
        verify_choice = input("Is the above data accurate (y/n)? \n").lower()
        if verify_choice in ("yes", "y"):                
            connection.commit()
            print("Submission successful!")
            return close_var
        else:
            print("Please resubmit the form.")
            return "RESUBMIT"

    except mysql.connector.Error as error:
        print("Failed to write to MySQL table: {}".format(error))

# 2 Collector Information Form - here: 2
def collector_form(connection, role): #docstring unfinished
    """
    """
    # add role authentication - Interviewer/Clerk?
    if role not in ["db_admin", "interviewer"]:
        print("Failed to access report: {}.".format(role_error.format(role)))
        return 

    print("Welcome to the Collector Form! Please enter/answer the following values and questions:")

    #Information about the Collector
    interview_date = input("When did the collector have their interview with the museum? Please input in yyyy-mm-dd format (can be null): ")
    interviewer = input("Interviewer's Last Name (can be null): ")
    
    # ----
    
    attempt = 0
    collector_fname = input("Collector's First Name: ")
    while collector_fname == "" and attempt < 3:
        collector_fname = input("Please input a valid first name: ")
        attempt += 1
        
    if attempt >= 3 and collector_fname == "":
        print("Fine, no form then >:(")
        return close_var
    
    # ----
    
    attempt = 0
    
    collector_lname = input("Collector's Last Name: ")
    while collector_lname == "" and attempt < 3:
        collector_lname = input("Please input a valid last name: ")
        attempt += 1
    
    if attempt >= 3 and collector_lname == "":
        print("Fine, no form then >:(")
        return close_var
    
    # ----
    
    attempt = 0
    street = input("Collector's Home Street (can be null): ")
    
    # ----

    city = input("Collector's Home City (can be null): ")
    state = input("Collector's Home State (Please input as the state's two-character abbreviation, such as \"GA\" for Georgia) (can be null): ")
    zipcode = input("Collector's Zip Code: ")
    is_actual_zip = zip_check(connection, zipcode)#, city, state)
    while (not is_actual_zip or zipcode == "")and attempt < 3:
        print("Oops, seems we couldn't find this zip in the database. \n")
        zipcode =   input("Please input a valid zip for the art: ")
        # city =      input("Please input a valid city for the art: ")
        # state =     input("Please input a valid state for the art: ")
        is_actual_zip = zip_check(connection, zipcode)#, city, state)
        attempt += 1
        
    if attempt >= 3 and (not is_actual_zip or zipcode=="") :
        print("Input form canceled - Invalid zip.")
        return close_var
    
    # ----
    
    areacode =      input("Collector's Area Code (can be null): ")
    areacode = "NULL" if areacode=="" else areacode
    
    number =        input("Collector's Phone Number (can be null): ")
    number = "NULL" if number=="" else number
    
    
    # ----

    ssn =           input("Collector's Social Security Number: ")
    invalid_ssn = collector_check(connection, ssn)#, collector_fname, collector_lname)
    
    attempt = 0
    # ssn is a primary key, so make sure to input something (non-repeated)
    while (ssn == "" or invalid_ssn) and attempt < 3:
        #if valid_ssn:
            #print("Oops, seems like you're committing identity theft. That SSN already exists!")
            
        ssn =       input("Please input a valid SSN for the collector: ")
        invalid_ssn = collector_check(connection, ssn)#, collector_fname, collector_lname)
        attempt += 1
        
    if attempt >= 3 and (invalid_ssn or ssn=="") :
        print("Input form canceled - Invalid SSN.")
        return close_var

    # ----
    
    #Information about the Collector's preferences and filters out invalid inputs
    attempt = 0
    themed =        input("Does this collector prefer certain artists, mediums, styles, or types of artwork? Please input yes or no: ").lower()
    while themed not in ("yes", "no", "y", "n") and attempt < 3:
        themed =    input("Invalid Input. Please input yes or no: ").lower()
        attempt += 1
    
    if themed == "yes" or themed == "y":
        artist_fname =  input("Preferred Artist's First Name (can be null): ")
        artist_lname =  input("Preferred Artist's Last Name (can be null): ")
        artist_lst =    name_authent(connection, artist_fname, artist_lname, "artist")
        if artist_lst == "Failed Authentication":
            print("Oops, guess the artist's name is null.")
            artist_fname, artist_lname, artist_name = "NULL", "NULL", "NULL"
        else:
            artist_fname = artist_lst[1]
            artist_lname = artist_lst[2]
            artist_name = artist_lst[0]
        
        us_type =       input("Preferred type (can be null): ")
        us_type = "NULL" if us_type == "" else us_type
        us_medium =     input("Preferred medium (can be null): ")
        
        us_medium = "NULL" if us_medium == "" else us_medium
        us_style =      input("Preferred style (can be null): ")
        us_style = "NULL" if us_style == "" else us_style
    
    elif themed == "no" or themed == "n": 
        artist_fname = "NULL"
        artist_lname = "NULL"
        us_type = "NULL"
        us_medium = "NULL"
        us_style = "NULL"

    # close condition - too many attempts
    else:
        print("Error - Too many attempts.")
        return close_var

    try:
        cursor1 = connection.cursor()
        cursor2 = connection.cursor()

        
        #Inserts the Collector's information into the Collector table
        artist_id_sql_form = """
                    SET @artistid = (
                                    SELECT 
                                        ArtistId 
                                    FROM Artist 
                                        WHERE firstName = %s 
                                        AND lastName = %s);
                    """
        cursor1.execute(artist_id_sql_form, (artist_fname, artist_lname))
        
        insert_sql_form = """
                    INSERT INTO Collector (socialSecurityNumber, firstName, lastName, interviewDate, interviewerName, areaCode, telephoneNumber, street, zip, collectionArtistId, collectionMedium, collectionStyle, collectionType)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, @artistid, %s, %s, %s);
                    """
        cursor2.execute(insert_sql_form, (ssn, collector_fname, collector_lname, interview_date, interviewer, areacode, number, street, zipcode, us_medium, us_style, us_type))
                
        # construct address so null values appear
        # address = ""
        # if street != "":
        #     address += street
        # if city != "":
        #     if address != "":
        #         address += ", "
        #     address += city
        # if state != "":
        #     if address != "":
        #         address += ", "
        #     address += state
        # if address != "":
        #     address += ", " 
        # address += zipcode
        address = address_construct()
        if areacode == "NULL" and number== "NULL":
            phone = "NULL"
        elif areacode == "NULL" and number != "NULL":
            phone = "???" + number
        elif areacode != "NULL" and number == "NULL":
            phone = areacode + "???????"
            
        else:
            phone = areacode + number
            
        
        print("\n\n\n\n\n")
        # verify that 
        print(" Collector's SSN: ", ssn, "\n",\
              "Collector Name: ", collector_fname, collector_lname, "\n",\
              "Interview Date: ", interview_date, "\n",\
              "Interviewer Last Name: ", interviewer, "\n",\
              "Collector's Phone #: ", phone, "\n",\
              "Collector's Address: ", address, "\n",\
              "Collection Artist's Name: ", artist_name, "\n",\
              "Usual Medium, Style, Type: ", us_medium, ", ", us_style, ", ", us_type, "\n")
        
        # flush cursor and close
        # cursor.fetchall()
        cursor1.close()
        cursor2.close()
        
        verify_choice = input("Is the above data accurate (y/n)? \n").lower()
        if verify_choice in ("yes", "y"):                
            connection.commit()
            print("Submission successful!")
            return None
        else:
            print("Please resubmit the form.")
            return "RESUBMIT"
            
    except mysql.connector.Error as error:
        print("Failed to write to MySQL table: {}".format(error))

# 3 Artwork Information Form - here: 3
def artwork_form(connection, role): #docstring unfinished
    """
    """
    # Add role authentifation - Interviewer/Clerk?
    if role not in ["db_admin", "interviewer"]:
        print("Failed to access report: {}.".format(role_error.format(role)))
        return 
    
    print("Welcome to the Artwork Form! Please enter/answer the following values and questions:")

    #Information about the Artwork
    artist_fname = input("Artist's First Name: ")
    artist_lname = input("Artist's Last Name: ")
    
    # let's attempt new func
    art_name_lst = name_authent(connection, artist_fname, artist_lname, "artist")
    if art_name_lst == "Failed Authentication":
        return
    artist_fname = art_name_lst[1]
    artist_lname = art_name_lst[2]
    
    title = input("Artwork Title: ")
    
    attempt = 0
    while title == "" and attempt < 3:
        title = input("Please input a valid artwork title: ")
        attempt += 1
    
    if attempt >= 3 and title == "":
        print("Fine, no form then >:(")
        return close_var
    
    # ----
    
    year = input("Year of Artwork's Completion (can be null): ")
    year = "NULL" if year == "" else year
    
    art_type = input("Type of Artwork (can be null): ")
    art_type = "NULL" if art_type == "" else art_type
    
    medium = input("Medium (can be null): ")
    medium = "NULL" if medium == "" else medium
    
    style = input("Style (can be null): ")
    style = "NULL" if style == "" else style
    
    length = input("Length (can be null): ")
    length = "NULL" if length == "" else length
    
    height = input("Height (can be null): ")
    height = "NULL" if height == "" else height
    #Concatenates the dimensions into a more readable form
    dimensions = length + " in X " + height + " in" if length != "" and height != "" else "NULL"
    
    # ----

    #Checks whether the piece is currently owned by someone other than the artist and filters out invalid inputs
    bool_owned = input("Is this piece currently owned by someone other than the artist? Please input (y/n): ")
    attempt = 0
    
    while bool_owned not in ("yes", "y", "no", "n") and attempt < 3:
        bool_owned = input("Please input either (y/n).")
        attempt += 1
    
    if bool_owned == "y" or bool_owned == "yes":
        owner_fname = input("Current Owner's First Name: ")
        owner_lname = input("Current Owner's Last Name: ")
        
        owner_lst = name_authent(connection, owner_fname, owner_lname, "collector")
        if owner_lst == "Failed Authentication":
            return 
        owner_fname = owner_lst[1]
        owner_lname = owner_lst[2]
        
        # ----
        
        street = input("Current Owner's Street (can be null): ")
        street = "NULL" if street == "" else street
        city = input("Current Owner's City: ")
        state = input("Current Owner's State: ")
        
        # ----
        
        zip_code = input("Current Owner's Zip Code: ")
        is_actual_zip = zip_check(connection, zip_code)#, city, state)
        while (not is_actual_zip or zip_code == "")and attempt < 3:
            print("Oops, seems we couldn't find this zip in the database. \n")
            zip_code =   input("Please input a valid zip for the art: ")
            # city =      input("Please input a valid city for the art: ")
            # state =     input("Please input a valid state for the art: ")
            is_actual_zip = zip_check(connection, zip_code)#, city, state)
            attempt += 1
            
        if attempt >= 3 and (not is_actual_zip or zip_code=="") :
            print("Fine. Null zip then.")
            zip_code = "NULL"
        
        # ----
        
        area_code = input("Current Owner's Area Code (can be null): ")
        area_code = "NULL" if area_code == "" else area_code
        
        number = input("Current Owner's Phone Number (can be null): ")
        number = "NULL" if number == "" else number
        
        

    elif bool_owned == "n" or bool_owned == "no":
        owner_lname = "NULL"
        owner_fname = "NULL"
        street = "NULL"
        zip_code = "NULL"
        area_code = "NULL"
        number = "NULL"
        
    else:
        print("Error - Too many attempts. ")
        return close_var
        
    # ----

    #Checks whether or not this piece is being offered by the gallery and filters out invalid inputs
    bool_offered = input("Has this piece been chosen to be offered by the gallery? Please input (y/n): ")
    attempt = 0
    
    while bool_offered not in ("yes", "y", "no", "n") and attempt < 3:
        bool_offered = input("Please input either (y/n). ")
        attempt += 1
    
    if bool_offered == "y" or bool_offered == "yes":
        date_listed = input("Date Listed (Please input in yyyy-mm-dd format) (can be null): ")
        asking_price = input("Asking Price (can be null): ")
        
    elif bool_offered == "n" or bool_offered == "no":
        date_listed = "0000-00-00"
        asking_price = "0.00"
        
    else:
        print("Error - Too many attempts. ")
        return close_var
        
    # ----

    try:
        #art_id_cursor, ssn_cursor, insert_cursor = connection.cursor(), connection.cursor(), connection.cursor()
        cursor = connection.cursor()
        
        # Checks whether or not the piece is currently owned by anyone other than the artists, then changes the table to be used accordingly
        if bool_owned == "yes" or bool_owned == "y":
            fname = owner_fname
            lname = owner_lname
            param = (fname, lname,)
            ssn_sql_form = """            
                                SELECT socialSecurityNumber 
                                FROM  Collector
                                    WHERE firstName = %s 
                                    AND lastName = %s;
                """
            if street != "NULL":
                ssn_sql_form += """AND street = %s"""
                param += (street,)
                
            if area_code != "NULL":
                ssn_sql_form += """AND zip = %s"""
                param += (zip_code,)
                
            if area_code != "NULL":
                ssn_sql_form += """AND areaCode = %s"""
                param += (area_code,)
                
            if number != "NULL":
                ssn_sql_form += """AND telephoneNumber = %s"""
                param += (number,)
                
            cursor.execute(ssn_sql_form, param)
            ssn_result = cursor.fetchone()
            if ssn_result:
                ssn = ssn_result[0]
            else:
                # collector is a foreign key, either NULL or a collector
                print("Error: No collector found. ")
                return
        else: 
            ssn = None                    
        
        #Retrieves the artist's ArtistId and the owner's SSN, and inserts all the necessary information into the Artwork table
        artist_id_sql_form = """
                            SELECT ArtistId 
                            FROM Artist    
                                WHERE firstName = %s 
                                AND lastName = %s;
            """
        cursor.execute(artist_id_sql_form, (artist_fname, artist_lname)) 
        artist_id_res = cursor.fetchone()
        artist_id = artist_id_res[0] 
        
        print("you made it this far!")
        insert_query_form = """
                INSERT INTO Artwork (ArtistId, workTitle, askingPrice, dateListed, dateReturned, dateShown, status, workMedium, workSize, workStyle, workType, workYearCompleted, collectorSocialSecurityNumber) 
                VALUES (%s, %s, %s, %s, NULL, NULL, 'for sale', %s, %s, %s, %s, %s, %s);
            """
        # set variable in query
        cursor.execute(insert_query_form, (artist_id, title, asking_price, date_listed, medium, dimensions, style, art_type, year, ssn))
                
        print("\n\n\n\n\n")
        
        if ssn != None:
            # construct address so null values appear
            if street == "NULL" and zip_code == "NULL":
                address = address_construct("", city, state, "")
                
            elif street == "NULL" and zip_code != "NULL":
                address = address_construct("", city, state, zip_code)
                
            elif street != "NULL" and zip_code == "NULL":
                address = address_construct(street, city, state, "")
                
            else:
                address = address_construct(street, city, state, zip_code)
                
            # address = ""
            # if street != "NULL":
            #     address += street
            # if city != "":
            #     if address != "":
            #         address += ", "
            #     address += city
            # if state != "":
            #     if address != "":
            #         address += ", "
            #     address += state
            # if address != "" and zip_code != "NULL":
            #     address += ", " 
            # address += zip_code
            
            if area_code == "NULL" and number== "NULL":
                phone = "NULL"
            elif area_code == "NULL" and number != "NULL":
                phone = "???" + number
            elif area_code != "NULL" and number == "NULL":
                phone = area_code + "???????"
                
            else:
                phone = area_code + number
            
            print(" Artwork Title: ", title, "\n",\
              "Artist Name: ", artist_fname, artist_lname, "\n",\
              "Owner Name: ", fname, lname, "\n",\
              "Owner Address: ",  address, "\n",\
              "Owner Phone #: ", phone, "\n",\
              "Owner SSN: ", ssn, "\n",\
              "Asking Price: ", asking_price, "\n",\
              "Date Listed: ", date_listed, "\n",\
              "Status: ", "for sale", "\n",\
              "Medium, Size, Style, Type: ", medium, ", ", dimensions, ", ", style, ", ", art_type, "\n")
        else:
            print(" Artwork Title: ", title, "\n",\
                  "Artist Name: ", artist_fname, artist_lname, "\n",\
                  "Asking Price: ", asking_price, "\n",\
                  "Date Listed: ", date_listed, "\n",\
                  "Status: ", "for sale", "\n",\
                  "Medium (dimensions), Size, Style, Type: ", medium, " (", dimensions, "), ", style, ", ", art_type, "\n")
        
        # flush cursor and close
        cursor.close()
        
        verify_choice = input("Is the above data accurate (y/n)? \n").lower()
        if verify_choice in ("yes", "y"):                
            connection.commit()
            print("Submission successful!")
            return None
        else:
            print("Please resubmit the form.")
            return "RESUBMIT"
            
    except mysql.connector.Error as error:
        print("Failed to write to MySQL table: {}".format(error))

# 4 Sale Invoice - here: 4
def sale_invoice(connection, role): #docstring unfinished
    """ UNTESTED - CHECK AUTHENTIFICATION PLEASE IT HAS TO WORK OR I WILL DIE
    """
    # add role authentication - Salesperson
    if role not in ["db_admin", "salesperson"]:
        print("Failed to access report: {}.".format(role_error.format(role)))
        return     
    
    print("Welcome to the Sale Invoice Form! Please enter/answer the following values/questions: ") 
    
    artist_fname = input("Artist's First Name: ")
    artist_lname = input("Artist's Last Name: ")
    
    # insert artist authentication
    artist_lst = name_authent(connection, artist_fname, artist_lname, "artist")
    if artist_lst == "Failed Authentication":
        return 
    artist_fname = artist_lst[1]
    artist_lname = artist_lst[2]
    
    # ----

    #Artwork's Information
    title = input("Title of Sold Artwork: ")
    
    # insert title authentication
    invalid_title = artwork_check(connection, title, artist_fname, artist_lname)
    attempt = 0
    while invalid_title and attempt < 3:
        title = input("Please provide an actual artwork title: ")
        attempt += 1 
    
    if attempt >= 3 and invalid_title:
        print("Quitting form: Invalid title.")
        return
        
    # ----

    # Current Owner's Information
    # confirm owner is different from artist
    bool_owned = input("Is this artwork owned by someone other than the artist? (y/n) ").lower()
    if bool_owned == "yes" or bool_owned == "y":
        owner_fname = input("Previous Owner's First Name: ")
        owner_lname = input("Previous Owner's Last Name: ")
    
        # owner_name authentication
        owner_lst = name_authent(connection, owner_fname, owner_lname, "collector")
        if owner_lst == "Failed Authentication":
            return 
        owner_fname = owner_lst[1]
        owner_lname = owner_lst[2]
    
    # ----

    owner_street = input("Previous Owner's Home Street Address: ")
    
    # ----

    owner_city = input("Previous Owner's Home City: ")
    owner_state = input("Previous Owner's Home State (Please input as the state's two-character abbreviation, such as \"GA\" for Georgia): ")
    owner_zip = input("Previous Owner's Zip Code: ")
    # Owner zip verification
    owner_zip_lst = zip_authent(connection, owner_zip, owner_city, owner_state)
    if owner_zip_lst == "Failed Authentication":
        return
    owner_zip = owner_zip_lst[0]
    owner_city = owner_zip_lst[1]
    owner_state = owner_zip_lst[2]
    
    # ----

    owner_areacode = input("Previous Owner's Area Code (can be null): ")
    owner_number = input("Previous Owner's Phone Number (can be null): ")

    # ----

    #Buyer's Information
    buyer_fname = input("New Owner's First Name: ")
    buyer_lname = input("New Owner's Last Name: ")
    
    # buyer name authentication
    buyer_lst = name_authent(connection, buyer_fname, buyer_lname, "buyer")
    if buyer_lst == "Failed Authentication":
        return
    buyer_fname = buyer_lst[1]
    buyer_lname = buyer_lst[2]
    # ----

    buyer_street = input("New Owner's Home Street Address: ")
    
    # ----

    buyer_city = input("New Owner's Home City: ")
    buyer_state = input("New Owner's Home State (Please input as the state's two-character abbreviation, such as \"GA\" for Georgia): ")
    buyer_zip = input("New Owner's Zip Code: ")
    # buyer zip authentication
    buyer_zip_lst = zip_authent(connection, buyer_zip, buyer_city, buyer_state)
    if owner_zip_lst == "Failed Authentication":
        return
    buyer_zip = buyer_zip_lst[0]
    buyer_city = buyer_zip_lst[1]
    buyer_state = buyer_zip_lst[2]
    
    # ----

    buyer_areacode = input("New Owner's Area Code (can be null): ")
    buyer_number = input("New Owner's Phone Number (can be null): ")

    # ----

    #Price Information
    price = input("Amount Paid for this Artwork: ")
    tax = input("Tax Paid on this Sale: ")

    # ----

    # Salesperson's Name
    sp_fname = input("Salesperson's First Name: ")
    sp_lname = input("Salesperson's Last Name: ")
   
    # Salesperson name authentication
    sp_lst = name_authent(connection, sp_fname, sp_lname, "salesperson")
    if buyer_lst == "Failed Authentication":
        return
    sp_fname = sp_lst[1]
    sp_lname = sp_lst[2]
    
    # ----

    #Date Filled Out
    date = input("Date of Sale (Please Input in yyyy-mm-dd format) (can be null): ")


    try:
        cursor = connection.cursor()

        #Checks the zip, city, and state values for the previous owner and the new owner with the Zips table, then adds them if they are not present in the table already
        # zip_check(owner_zip, owner_city, owner_state)
        # zip_check(buyer_zip, buyer_city, buyer_state)

        # Gets the next largest Invoice Number
        get_max_num =       """
                            SELECT 
                                MAX(invoiceNumber) 
                            FROM Sale;
                            """
        cursor.execute(get_max_num)
        max_num = cursor.fetchone()[0]
        max_num += 1

        #First get the artistID
        get_artist_id =     """
                            SELECT 
                                ArtistId 
                            FROM Artist 
                                WHERE firstName = %s 
                                AND lastName = %s
                            """
        cursor.execute(get_artist_id, (artist_fname, artist_lname))
        artist_id = cursor.fetchone()[0]

        #Get the artworkID
        get_artwork_id =    """
                            SELECT artworkId FROM Artwork WHERE workTitle = %s AND artistId = %s
                            """
        cursor.execute(get_artwork_id, (title, artist_id))
        artwork_id = cursor.fetchone()[0]

        #Get the buyerID
        get_buyer_id =      """
                            SELECT buyerId FROM Buyer WHERE firstName = %s AND lastName = %s
                            """
        cursor.execute(get_buyer_id, (buyer_fname, buyer_lname))
        buyer_id = cursor.fetchone()[0]

        #Get the salesperson SSN
        get_ssn =           """
                            SELECT socialSecurityNumber FROM Salesperson WHERE firstName = %s AND lastName = %s
                            """
        cursor.execute(get_ssn, (sp_fname, sp_lname))
        sp_ssn = cursor.fetchone()[0]

        #Insert the values into the Sale table
        sql_form =          """
                            INSERT INTO Sale (invoiceNumber, artworkId, saleDate, salePrice, saleTax, buyerId, salespersonSSN)
                            VALUES (%s, %s, %s, %s, %s, %s, %s)
                            """
        cursor.execute(sql_form, (max_num, artwork_id, date, price, tax, buyer_id, sp_ssn))
        
        cursor.close()
        
        # if sp_ssn != None:
        #     # construct address so null values appear
        #     address = ""
        #     if street != "NULL":
        #         address += street
        #     if city != "":
        #         if address != "":
        #             address += ", "
        #         address += city
        #     if state != "":
        #         if address != "":
        #             address += ", "
        #         address += state
        #     if address != "" and zip_code != "NULL":
        #         address += ", " 
        #     address += zip_code
        buyer_address = address_construct(buyer_street, buyer_city, buyer_state, buyer_zip)
        
        if sp_ssn != None:
            owner_address = address_construct(owner_street, owner_city, owner_state, owner_zip)
            
            print(" Artwork Title: ", title, "\n",\
              "Artist Name: ", artist_fname, artist_lname, "\n",\
              "Owner Name: ", owner_lst[0], "\n",\
              "Owner Address: ",  owner_address, "\n",\
              "Owner Phone #: ", owner_areacode, owner_number, "\n",\
              "Buyer Name: ", buyer_lst[0], "\n",\
              "Buyer Address: ",  buyer_address, "\n",\
              "Buyer Phone #: ", buyer_areacode, owner_number, "\n",\
              "Price: ", price, "\n",\
              "Tax: ", tax, "\n",\
              "Salesperson Name: ", sp_lst[0], "\n",\
              "Date Sold: ", date, "\n")
        else:
            print(" Artwork Title: ", title, "\n",\
              "Artist Name: ", artist_fname, artist_lname, "\n",\
              "Artist Address: ",  owner_address, "\n",\
              "Artist Phone #: ", owner_areacode, owner_number, "\n",\
              "Buyer Name: ", buyer_lst[0], "\n",\
              "Buyer Address: ",  buyer_address, "\n",\
              "Buyer Phone #: ", buyer_areacode, owner_number, "\n",\
              "Price: ", price, "\n",\
              "Tax: ", tax, "\n",\
              "Salesperson Name: ", sp_lst[0], "\n",\
              "Date Sold: ", date, "\n")

        
        verify_choice = input("Is the following information above accurate? (y/n) ").lower()
        if verify_choice == "y" or verify_choice == "yes":
            print("Submission successful!")
            connection.commit()
        else:
            print("Please resubmit the form. ")
            return
    except mysql.connector.Error as error:
        print("Failed to write to MySQL table: {}".format(error))
        
# 5 Mailing List - here: 5
def mailing_list(connection, role): # docstring unfinished
    """
    """
    if role not in ["db_admin", "gallery owner"]:
        print("Failed to access report: {}.".format(role_error.format(role)))
        return 
    
    print("Welcome to the Mailing List Form! Please enter/answer the following values/questions.")

    #Potential Customer's Information
    fname = input("Potential Customer's First Name: ")
    
    attempt = 0
    while fname == "" and attempt < 3:
        fname = input("Please input a valid first name: ")
        attempt += 1
        
    if attempt >= 3 and fname == "":
        print("Fine, no form then >:(")
        return close_var
    
    
    lname = input("Potential Customer's Last Name: ")
    attempt = 0
    while lname == "" and attempt < 3:
        lname = input("Please input a valid first name: ")
        attempt += 1
        
    if attempt >= 3 and lname == "":
        print("Fine, no form then >:(")
        return close_var
        
    name = fname.strip(" ") + " " + lname.strip(" ")
    
    # ----
        
    street = input("Potential Customer's Street Address (can be null): ")
    
    # ----
    
    city = input("Potential Customer's Home City: ")
    state = input("Potential Customer's Home State (Please input as the state's two-character abbreviation, such as \"GA\" for Georgia): ")
    
    zipcode = input("Potential Customer's Zip Code: ")
    
    # Zip Authenticate
    cust_zip_lst = zip_authent(connection, zipcode, city, state)
    if cust_zip_lst == "Failed Authentication":
        return
    zipcode = cust_zip_lst[0]
    city = cust_zip_lst[1]
    state = cust_zip_lst[2]
    
    # ----
    
    areacode = input("Potential Customer's Area Code (can be null): ")
    number = input("Potential Customer's Phone Number (can be null): ")
    date = input("When was the form filled in? Please input this data in yyyy-mm-dd format: ")
    
    # ----
    
    # Asks whether the potential customer has preferences
    bool_preferences = input("Does the potential customer have preferences on the artist, style, type, or medium of their artwork? Please input yes or no: ").lower()
    
    # Filters Inputs
    while bool_preferences not in ("yes", "y", "no", "n"):
        bool_preferences = input("Invalid Input. Please input yes or no: ").lower()
        
    if bool_preferences == "yes" or bool_preferences == "y":
        artist_fname = input("Preferred Artist's First Name: ")
        artist_lname = input("Preferred Artist's Last Name: ")
        
        # Artist Name Authenticate - make sure its an actual artist
        artist_lst = name_authent(connection, artist_fname, artist_lname, "artist")
        if artist_lst == "Failed Authentication":
            print("Oops, guess there isn't an preferred artist. \n")
            artist_fname, artist_lname, artist_name = "NULL", "NULL", "NULL"
        else:
            artist_fname = artist_lst[1]
            artist_lname = artist_lst[2]
            artist_name = artist_lst[0]
        
        # ----
        
        style = input("Preferred Style (can be null): ")
        style = "NULL" if style == "" else style
        pref_type = input("Preferred Type (can be null): ")
        pref_type = "NULL" if pref_type == "" else pref_type
        medium = input("Preferred Medium (can be null): ")
        medium = "NULL" if medium == "" else medium
    else:
        artist_fname = "NULL"
        artist_lname = "NULL"
        artist_name = "NULL"
        style = "NULL"
        pref_type = "NULL"
        medium = "NULL"
    
    try:
        cursor = connection.cursor()
    
        #Checks the zipcode, city, and state with the Zips table
        #zip_check(zipcode, city, state)
        
        artist_id_form = """
                        SET @artistID = (
                                        SELECT 
                                            ArtistId 
                                        FROM Artist 
                                            WHERE firstName = %s 
                                            AND lastName = %s);
                        """
        #Inserts the information into the PotentialCustomer table
        sql_form =  """
                    INSERT INTO PotentialCustomer (firstName, lastName, areaCode, telephoneNumber, street, zip, dateFilledIn, preferredArtistId, preferredMedium, preferredStyle, preferredType)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, @artistID, %s, %s, %s)
                    """
        cursor.execute(artist_id_form, (artist_fname, artist_lname,))            
        cursor.execute(sql_form, (fname, lname, areacode, number, street, zipcode, date, medium, style, pref_type))
        
        address = address_construct(street, city, state, zipcode)
        
        print("\n\n\n\n\n")
        # verify that 
        print("Date Filled in: ", date, "\n",\
              "Potential Buyer's Name: ", name, "\n",\
              "Potential Buyer's Address: ", address, "\n",\
              "Potential Buyer's Phone #: ", areacode, number, "\n",\
              "Potential Buyer's Preferred Artist: ", artist_name, "\n",\
              "Preferred  Medium, Style, Type: ", medium, ", ", style, ", ", pref_type, "\n")
        
        # flush cursor and close
        # cursor.fetchall()
        cursor.close()
        
        verify_choice = input("Is the above data accurate (y/n)? \n").lower()
        if verify_choice in ("yes", "y"):                
            connection.commit()
            print("Submission successful!")
            return None
        else:
            print("Please resubmit the form.")
            return "RESUBMIT"
        
    except mysql.connector.Error as error:
        print("Failed to write to MySQL table: {}".format(error))
 
# 6 Zip Form (af) - here: 6
def zip_form(connection, role):
    """
    """
    if role not in ["db_admin", "gallery owner"]:
        print("Failed to access report: {}.".format(role_error.format(role)))
        return     
    
    print("Welcome to the Zip Form! Please enter/answer the following values/questions.")

    # add role authentification - Gallery Owner
    
    city = input("Home City (can be null): ")
    state = input("Home State (Please input as the state's two-character abbreviation, such as \"GA\" for Georgia) (can be null): ")
    zipcode = input("Zip Code: ")
    
    # Check to see if Zip in Zips table
    attempt = 0
    invalid_zip = zip_check(connection, zipcode, city, state)
    while invalid_zip and attempt < 3:
        zipcode = input("Please input a different zipcode: ")
        city = input("Please input a different city: ")
        state = input("Please input a different state: ")
    
    if attempt >= 3 and (invalid_zip or zipcode=="") :
        print("Input form canceled - Invalid zip.")
        return close_var
    
    try:
        cursor = connection.cursor()
    
        #Checks the zipcode, city, and state with the Zips table
        #zip_check(zipcode, city, state)
        
           #Inserts the information into the PotentialCustomer table
        sql_form =  """
                    INSERT INTO Zips (zip, city, state)
                    VALUES (%s, %s, %s)
                    """

        cursor.execute(sql_form, (zipcode, city, state))
                
        print("\n\n\n\n\n")
        # verify that 
        print("Zip Code: ", zipcode, "\n",\
              "City: ", city, "\n",\
              "State: ", state, "\n",\
              )
        
        # flush cursor and close
        # cursor.fetchall()
        cursor.close()
        
        verify_choice = input("Is the above data accurate (y/n)? \n").lower()
        if verify_choice in ("yes", "y"):                
            connection.commit()
            print("Submission successful!")
            return None
        else:
            print("Please resubmit the form.")
            return "RESUBMIT"
        
    except mysql.connector.Error as error:
        print("Failed to write to MySQL table: {}".format(error))

# 7 Salesperson Form (af) - here: 7
def salesperson_form(connection, role): # docstring unfinished
    """
    """
    # add role authentication - gallery owner
    if role not in ["db_admin", "gallery owner"]:
        print("Failed to access report: {}.".format(role_error.format(role)))
        return 

    print("Welcome to the Salesperson Form! Please enter/answer the following values/questions:")
    
    attempt = 0
    #Information about the artist
    sp_fname =  input("Salesperson's first name: ")
    while sp_fname == "" and attempt < 3:
        sp_fname = input("Please input a valid first name: ")
        attempt += 1
        
    if attempt >= 3 and sp_fname == "":
        print("Fine, no form then >:(")
        return close_var
    
    # ----
        
    sp_lname =  input("Salesperson's last name: ")
    
    while sp_lname == "" and attempt < 3:
        sp_lname = input("Please input a valid last name: ")
        attempt += 1
    
    if attempt >= 3 and sp_lname == "":
        print("Fine, no form then >:(")
        return close_var
    
    # ----
    
    ssn = input("Salesperson's SSN: ")  
    # verify no other existing SSN
    ssn = ssn_authent(connection, ssn, "Salesperson")
    if ssn == "Failed Authentication":
        return
    
    street =        input("Salesperson's home street (can be null): ")
    
    # ----
    
    city =          input("Salesperson's home city: ")
    state =         input("Salesperson's home state. Please input the state's two-letter name, such as \"GA\": ")
    zipcode =       input("Salesperson's zip code: ")
    # is_actual_zip = zip_check(connection, zipcode)#, city, state)
    # while (not is_actual_zip or zipcode == "")and attempt < 3:
    #     print("Oops, seems we couldn't find this zip in the database. \n")
    #     zipcode =   input("Please input a valid zip for the art: ")
        
    #     # city =      input("Please input a valid city for the art: ")
    #     # state =     input("Please input a valid state for the art: ")
    #     is_actual_zip = zip_check(connection, zipcode)#, city, state)
    #     attempt += 1
        
    # # specifically, invalid zip after 3 attempts - if after 3 attempts valid, should run
    # if attempt >= 3 and (not is_actual_zip or zipcode=="") :
    #     print("Input form canceled - Invalid zip.")
    #     return close_var
    zip_lst = zip_authent(connection, zipcode, city, state)
    if zip_lst == "Failed Authentication":
        return
    zipcode = zip_lst[0]
    city = zip_lst[1]
    state = zip_lst[2]
    
    # ----

    # area_code =     input("Artist's area code: ")
    # phone_no =      input("Artist's phone number: ")

    try:
        cursor = connection.cursor()  
            
        #Inserts the information into the Salesperson table
        sql_form = """
                    INSERT INTO Salesperson 
                        (socialSecurityNumber, firstName, lastName, street, zip)
                    VALUES 
                        (%s, %s, %s, %s, %s)
                   """
        cursor.execute(sql_form, (ssn, sp_fname, sp_lname, street, zipcode, ))
        
        # flush cursor and close
        cursor.close()
        
        # construct address so null values appear
        address = address_construct(street, city, state, zipcode)
        
        print("\n\n\n\n\n")
        # verify that 
        print(" Salesperson's Name: ", sp_fname, sp_lname, "\n",\
              "Salesperson's Address: ", address, "\n",\
              "Salesperson's SSN: ", ssn, "\n",\
              )
        
        verify_choice = input("Is the above data accurate (y/n)? \n").lower()
        if verify_choice in ("yes", "y"):                
            connection.commit()
            print("Submission successful!")
            return close_var
        else:
            print("Please resubmit the form.")
            return "RESUBMIT"

    except mysql.connector.Error as error:
        print("Failed to write to MySQL table: {}".format(error))
        
# 8 Artshow Form (af) - here: 8
def artshow_form(connection, role): # docstring unfinished
    """ 
    """
    # add role authentication - gallery owner
    if role not in ["db_admin", "gallery owner"]:
        print("Failed to access report: {}.".format(role_error.format(role)))
        return 

    print("Welcome to the Artshow Form! Please enter/answer the following values/questions:")
    
    attempt = 0
    #Information about the artist
    show_title =  input("Title of the Show: ")
    
    # Artshow authentification
    show_title = artshow_authent(connection, show_title)
    if show_title == "Failed Authentication":
        return
       
    # ----
        
    bool_fa = input("Does this show have a featured artist? (y/n) ").lower()
    attempt = 0
    while bool_fa not in ("yes", "y", "no", "n") and attempt < 3:
        bool_fa = input("Please enter either (y/n). ").lower()
    
    if bool_fa in ("yes", "y"):
        f_artist_fname = input("Please enter their first name: ")
        f_artist_lname = input("Now, their last name: ")
        f_artist_name = f_artist_fname.strip(" ") + " " + f_artist_lname.strip(" ")
        f_artist_lst = name_authent(connection, f_artist_fname, f_artist_lname, "artist")
        if f_artist_lst == "Failed Authentication":
            return
        f_artist_fname = f_artist_lst[1]
        f_artist_lname = f_artist_lst[2]
    
    else:
        f_artist_fname, f_artist_lname = "NULL", "NULL"
        
    # ----
    
    theme = input("What is the general theme of the shown (can be null): ")
    theme = "NULL" if theme=="" else theme
    
    # ----
    
    print("For the following questions, please use the following format: yyyy-mm-dd")
    opening = input("When does the show start: ")
    closing = input("When does the show end: ")
    
    # verify the dates are valid
    date1 = datetime.strptime(opening, "%Y-%m-%d")
    date2 = datetime.strptime(closing, "%Y-%m-%d")
    attempt = 0
    while date1 > date2 and attempt < 3:
        print("Please input valid opening and closing dates.")
        opening = input("When does the show start: ")
        closing = input("When does the show end: ")
        date1 = datetime.strptime(opening, "%Y-%m-%d")
        date2 = datetime.strptime(closing, "%Y-%m-%d")
    if attempt < 3 and date1 > date2:
        print("Fine. Opening Dates and Closing Dates are both null.")
        opening = "NULL"
        closing = "NULL"

    try:
        cursor = connection.cursor()  
            
        # need to grab artistid
        f_artist_id_sql = """
                            SELECT ArtistId 
                            FROM Artist    
                                WHERE firstName = %s 
                                AND lastName = %s;
            """
        cursor.execute(f_artist_id_sql, (f_artist_fname, f_artist_lname)) 
        f_artist_id_res = cursor.fetchone()
        f_artist_id = f_artist_id_res[0] 
        
        #Inserts the information into the Salesperson table
        sql_form = """
                    INSERT INTO ArtShow 
                        (showTitle, showFeaturedArtistId, showClosingDate, showTheme, showOpeningDate)
                    VALUES 
                        (%s, %s, %s, %s, %s)
                   """
        cursor.execute(sql_form, (show_title, f_artist_id, closing, theme, opening))
        
        # flush cursor and close
        cursor.close()
        
        print("\n\n\n\n\n")
        # verify that 
        print(" Show's Title: ", show_title, "\n",\
              "Featured Artist's Name: ", f_artist_name, "\n",\
              "Show Theme: ", theme, "\n",\
              "Show Schedule: ", opening, "-", closing, "\n",\
              )
        
        verify_choice = input("Is the above data accurate (y/n)? \n").lower()
        if verify_choice in ("yes", "y"):                
            connection.commit()
            print("Submission successful!")
            return close_var
        else:
            print("Please resubmit the form.")
            return "RESUBMIT"

    except mysql.connector.Error as error:
        print("Failed to write to MySQL table: {}".format(error))