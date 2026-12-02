# -*- coding: utf-8 -*-
"""
Created on Tue Apr 15 12:06:15 2025

@author: William Zoeller
"""

# modules needed for all reports
try:
    import pandas as pd
except ImportError:
    raise ImportError("Pandas not installed. Please refer to documentation for installation.")    
try:
    from tabulate import tabulate
except ImportError:
    raise ImportError("tabulate not installed. Refer to the documentation for installation.")
    
# connector module, required for db access
try:
    import mysql.connector
except ImportError:
    raise ImportError("mysql_connector.py not installed. Refer to the documentation for installation.")

# used to determine accurate dates in funcs
try:
    from datetime import datetime, timedelta
except ImportError:
    raise ImportError("datetime not installed. Refer to the documentation for installation.")

role_error = "Access Denied. Role privileges invalid. Current role: {}"
default_role="potential customer"
# Given Reports - all presume a connection has been established and the cursor rendered

# 6 Report of Active Artists - here: 1
def active_artist_report(connection, role=default_role):
    """ Returns a report of important information concerning all artists in the 
    Furman Art Gallery. Includes date of report.
    ONLY OWNER SHOULD SEE ALL ACTIVE ARTISTS
    """
    if role not in ["db_admin", "gallery owner"]:
        print("Failed to access report: {}.".format(role_error.format(role)))
        return 
    
    print("Hey! Welcome to the Active Artist Report! Hopefully you're supposed to have access. \n")
    
    # establish connectino to server for sql cmds
    cursor = connection.cursor()

    try:        
        sql_select_query = """
            SELECT 
            	CONCAT(firstName, " ", lastName) AS ArtistName, 
            	CONCAT(street, ", ", city, ", ", state, " ", Artist.zip) AS Address,
            	CONCAT(areaCode, "", telephoneNumber) AS Phone,
                usualType,
                usualMedium,
                usualStyle,
                salesLastYear,
                salesYearToDate 
            FROM Artist, Zips 
            	WHERE Zips.zip=Artist.zip;
            """
        # set variable in query
        cursor.execute(sql_select_query)

        # fetch result
        record = cursor.fetchall()
        
        
        # define table
        cols = ["Artist Name", "Address", "Phone Number", "Type", "Medium", "Style", "Sales Last Year", "Sales YTD"]
        artist_table = pd.DataFrame(record, columns=cols)
           
        # make table readable
        pd.set_option('display.max_colwidth', None)
        pd.set_option('display.expand_frame_repr', False)  
        print("Date of Report: ", datetime.now().strftime("%m-%d-%Y"))
        print(tabulate(artist_table, headers=cols, tablefmt='github', showindex=False))
        print("\n")
        
        # don't leave cursor open
        cursor.close()

    except mysql.connector.Error as error:
        print("Failed to get record from MySQL table: {}. Closing connection".format(error))
   
# 7 Individual Artist Sales Report - here: 2
def specific_artist_report(connection, given_artist, role=default_role):
    """Returns important information for a specified artist
    Only given artist and owner should be able to see this"""    
    if role not in ["db_admin", "gallery owner", "artist"]:
        print("Failed to access report: {}.".format(role_error.format(role)))
        return
    
    print("Hey! Welcome to the Specific Artist Report! Hopefully you're supposed to have access. \n")
    
    # establish connectino to server for sql cmds
    cursor = connection.cursor()
    
    try:
        if given_artist!=None:
            # Ensure name is correct length
            if len(given_artist.split(" ")) != 2:
                print("Failed to get record from table - Invalid Name.")
                return
            
            # get period
            print("\n Please type the following dates in the format: yyyy-mm-dd ")
            start_input = input("\n Please enter a beginning range (can be null): ")
            end_input = input("\n Please enter a end range (otherwise, current day): ")
            
            start_range = "00-00-0000" if start_input == "" else start_input
            end_range = datetime.now().strftime("%Y-%m-%d") if end_input == "" else end_input
            
            # now, we need the artist info
            artist_param = (given_artist, )
            work_param = (given_artist, start_range, end_range)
            
            sql_select_artist_query = """
            	SELECT 
            		lastName AS ArtistLastName, 
                	firstName AS ArtistFirstName, 
                	street, 
                	city, 
                	state, 
                	a.zip, 
                	areaCode, 
                	telephoneNumber 
            	FROM Artist a, Zips z
                    WHERE a.zip=z.zip
                    
                    AND CONCAT(a.firstName, " ", a.lastName)=%s;"""
           # print(sql_select_artist_query)

            # now, we can retrieve the sold artwork AND total sale price using a view
            sql_select_soldwork_query = """
                SELECT 
                    workTitle as Title,
                    dateListed as 'Date Listed',
                    workType as Type,
                    workMedium as Medium,
                    workStyle as Style,
                    workYearCompleted as Year,
                    askingPrice as 'Asking Price',
                    
                    salePrice as 'Sell Price',
                    saleDate as 'Date Sold'
                FROM ArtistSoldArtwork 
                    WHERE ArtistName=%s
                    AND dateListed BETWEEN %s AND %s;
                """
                
            sql_select_soldwork_sale_query = """    
                SELECT SUM(salePrice) 
                FROM ArtistSoldArtwork
                    WHERE ArtistName=%s
                    AND dateListed BETWEEN %s AND %s;
                """

            # now, the same for returned artwork
            sql_select_returnedwork_query = """
                SELECT 
                    workTitle, 
                    dateListed,
                    workType,
                    workMedium,
                    workStyle,
                    workYearCompleted,
                    askingPrice,
                    
                    dateReturned                    
                FROM ArtistReturnedArtwork 
                    WHERE ArtistName=%s
                    AND dateListed BETWEEN %s AND %s;
                """         
            # lastly, for sale work
            sql_select_forsalework_query = """
                SELECT 
                    workTitle as Title,
                    dateListed as 'Date Listed',
                    workType as Type,
                    workMedium as Medium,
                    workStyle as Style,
                    workYearCompleted as Year,
                    askingPrice as 'Asking Price'
                FROM ArtistForSaleArtwork 
                    WHERE ArtistName=%s
                    AND dateListed BETWEEN %s AND %s;
                """
            
            sql_select_forsalework_price_query = """
                SELECT 
                    SUM(askingPrice) AS TotalAskingPrice 
                FROM ArtistForSaleArtwork
                    WHERE ArtistName=%s
                    AND dateListed BETWEEN %s AND %s;
                """  
                
            # sql_select_artist_query, sql_select_soldwork_query, sql_select_returnedwork_query, sql_select_forsalework_query
            # retrieve and execute queries
            cursor.execute(sql_select_artist_query, artist_param)
            artist_record = cursor.fetchall()
                
            cursor.execute(sql_select_soldwork_query, work_param)
            sold = cursor.fetchall()
            cursor.execute(sql_select_soldwork_sale_query, work_param)
            sale_result = cursor.fetchall()
            total_sale = 0.00 if sale_result[0][0] == None else tabulate(pd.Series(sale_result), tablefmt="plain", showindex=False)
                
                
            cursor.execute(sql_select_returnedwork_query, work_param)
            returned = cursor.fetchall()
                
            cursor.execute(sql_select_forsalework_query, work_param)
            for_sale = cursor.fetchall()
            cursor.execute(sql_select_forsalework_price_query, work_param)
            fs_result = cursor.fetchall()
            total_asking_price = 0.00 if fs_result[0][0] == None else tabulate(pd.Series(fs_result), tablefmt="plain", showindex=False)

            # close cursor before table generation
            cursor.close()
            
            # User inputs invalid artist name or not their name
            # else:
            #     Exception("Failed to get record from table: {} - Name Invalid.".format(mysql.connector.Error))
                
                
            # Format tables
            artist_cols = ["Last Name", "First Name", "Street", "City", "State", "Zip", "Area Code", "Telephone #"]
            sold_cols = ["Title", "Date Listed", "Type", "Medium", "Style", "Year", "Asking Price", "Sell Price", "Date Sold"]
            return_cols = ["Title", "Date Listed", "Type", "Medium", "Style", "Year", "Asking Price", "Date Returned"]
            for_sale_cols = ["Title", "Date Listed", "Type", "Medium", "Style", "Year", "Asking Price"]

            artist_table = pd.DataFrame(artist_record, columns=artist_cols)
            sold_table = pd.DataFrame(sold, columns=sold_cols)
            returned_table = pd.DataFrame(returned, columns=return_cols)
            for_sale_table = pd.DataFrame(for_sale, columns=for_sale_cols)

                    
            # Make table look nice and print
            pd.set_option('display.max_colwidth', None) 
            pd.set_option('display.expand_frame_repr', False)  
            print("Date of Report: ", datetime.now().strftime("%m-%d-%Y"))
            print(tabulate(artist_table, headers=artist_cols, tablefmt='github', showindex=False), "\n")
            
            print("Works Sold:")
            print(tabulate(sold_table, headers=sold_cols, tablefmt='github', showindex=False), "\n")
            print("Total Sale Price: ", total_sale, "\n")
            
            print("Works Returned:")
            print(tabulate(returned_table, headers=return_cols, tablefmt='github', showindex=False), "\n")
            
            print("Works For Sale:")
            print(tabulate(for_sale_table, headers=for_sale_cols, tablefmt='github', showindex=False), "\n")
            print("Total Asking Price: ", total_asking_price, "\n")
                
        # User inputs invalid collector name or not their name
        else:
            print("Failed to get record from table - Name Invalid.")
            return

    except mysql.connector.Error as error:
        print("Failed to get record from MySQL table: {}.".format(error))
  
# 8 Collectors Summary Report - here: 3
def full_collector_report(connection, role=default_role):
    """ Returns a report of important information concerning all collectors in the 
    Furman Art Gallery
    ONLY DB MANAGER/OWNER SHOULD SEE ALL ACTIVE COLLECTORS
    """
    if role not in ["db_admin", "gallery owner"]:
        print("Failed to access report: {}.".format(role_error.format(role)))
        return 
    
    print("Hey! Welcome to the Active Collector Report! Hopefully you're supposed to have access. \n")
    
    # establish connectino to server for sql cmds
    cursor = connection.cursor()
    
    try:
        sql_select_query = """
        SELECT 
        	CONCAT(c.firstName, " ", c.lastName) AS CollectorName, 
           	CONCAT(c.street, ", ", zp.city, ", ", zp.state, " ", c.zip) AS Address,
            CONCAT(c.areaCode, "", c.telephoneNumber) AS Phone, 
            CONCAT(a.firstName, " ", a.lastName) AS PreferredArtist, 
            c.collectionType, 
            c.collectionMedium, 
            c.collectionStyle, 
            c.salesLastYear, 
            c.salesYearToDate
        FROM Collector c, Zips zp, Artist a
        	WHERE c.zip=zp.zip
        	AND c.collectionArtistId=a.ArtistId;
            """

        # set variable in query
        cursor.execute(sql_select_query)
        # fetch result
        record = cursor.fetchall()
        
        # close cursor before table generation
        cursor.close()
        
        # define table
        cols = ["Collector Name", "Address", "Phone Number", "Preferred Artist", "Preferred Type", "Preferred Medium", "Preferred Style", "Sales Last Year", "Sales YTD"]
        artist_table = pd.DataFrame(record, columns=cols)
           
        # make table readable
        pd.set_option('display.max_colwidth', None)
        pd.set_option('display.expand_frame_repr', False)  
        print("Date of Report: ", datetime.now().strftime("%m-%d-%Y"))
        print(tabulate(artist_table, headers=cols, tablefmt='github', showindex=False))
        print("\n")

    except mysql.connector.Error as error:
        print("Failed to get record from MySQL table: {}. Closing connection".format(error))
       
# 9 Individual Collector Sales Report - here: 4
def specific_collector_report(connection, given_collector, role=default_role):
    """Returns important information for a specified collector 
    Only given collector and owner should be able to see this"""
    
    if role not in ["db_admin", "gallery owner", "collector"]:
        print("Failed to access report: {}.".format(role_error.format(role)))
        return 
    
    print("Hey! Welcome to the Specific Collector Report! Hopefully you're supposed to have access. \n")
    
    cursor = connection.cursor()
    
    try:        
        if given_collector!=None:
            # Ensure name is valid length
            if len(given_collector.split(" ")) != 2:
                print("Failed to get record from table - Invalid Name.")
                return
            
            # next, grab period
            print("\n Please type the following dates in the format: yyyy-mm-dd ")
            start_input = input("\n Please enter a beginning range (can be null): ")
            end_input = input("\n Please enter a end range (otherwise, current day): ")
            
            start_range = "00-00-0000" if start_input else start_input
            end_range = datetime.now().strftime("%Y-%m-%d") if end_input == "" else end_input
            
            # now, we need the collector info
            sql_select_collector_query = """
            	SELECT 
            		lastName AS CollectorLastName, 
                	firstName AS CollectorFirstName, 
                	street, 
                	city, 
                	state, 
                	c.zip, 
                	areaCode, 
                	telephoneNumber 
            	FROM Collector c, Zips z
                    WHERE c.zip=z.zip
                    AND CONCAT(c.firstName, " ", c.lastName)=%s;
                """
            coll_param = (given_collector, )
            work_param = (given_collector, start_range, end_range)

            # now, we can retrieve the sold artwork AND total sale price using a view
            sql_select_soldwork_query = """
                SELECT 
                    workTitle as Title,
                    ArtistName as Artist,
                    workType as Type,
                    workMedium as Medium,
                    workStyle as Style,
                    workYearCompleted as Year,
                    askingPrice as 'Asking Price',
                    
                    salePrice as 'Sell Price',
                    saleDate as 'Date Sold'
                FROM CollectorSoldArtwork 
                    WHERE CollectorName=%s
                    AND dateListed BETWEEN %s AND %s;
                """
                
            sql_select_soldwork_sale_query = """    
                SELECT SUM(salePrice) 
                FROM CollectorSoldArtwork
                    WHERE CollectorName=%s
                    AND dateListed BETWEEN %s AND %s;
                """

            # now, the same for returned artwork
            sql_select_returnedwork_query = """
                SELECT 
                    workTitle as Title,
                    ArtistName as Artist,
                    workType as Type,
                    workMedium as Medium,
                    workStyle as Style,
                    workYearCompleted as Year,
                    askingPrice as 'Asking Price',
                    
                    dateReturned as 'Date Returned'
                FROM CollectorReturnedArtwork 
                    WHERE CollectorName=%s
                    AND dateListed BETWEEN %s AND %s;
                """        
                
            # lastly, for sale work
            sql_select_forsalework_query = """
                SELECT 
                    workTitle as Title,
                    ArtistName as Artist,
                    workType as Type,
                    workMedium as Medium,
                    workStyle as Style,
                    workYearCompleted as Year,
                    askingPrice as 'Asking Price'
                    
                FROM CollectorForSaleArtwork 
                    WHERE CollectorName=%s
                    AND dateListed BETWEEN %s AND %s;
                """        
            
            sql_select_forsalework_price_query = """
                SELECT 
                    SUM(askingPrice) AS TotalAskingPrice 
                FROM CollectorForSaleArtwork
                    WHERE CollectorName=%s
                    AND dateListed BETWEEN %s AND %s;
                """   

        # sql_select_artist_query, sql_select_soldwork_query, sql_select_returnedwork_query, sql_select_forsalework_query
            # retrieve and execute queries
            cursor.execute(sql_select_collector_query, coll_param)
            coll_record = cursor.fetchall()
            

            cursor.execute(sql_select_soldwork_query, work_param)
            sold = cursor.fetchall()
            cursor.execute(sql_select_soldwork_sale_query, work_param)
            sale_result = cursor.fetchall()
            total_sale = 0.00 if sale_result[0][0] == None else tabulate(pd.Series(sale_result), tablefmt="plain", showindex=False)
            
            
            cursor.execute(sql_select_returnedwork_query, work_param)
            returned = cursor.fetchall()
            
            cursor.execute(sql_select_forsalework_query, work_param)
            for_sale = cursor.fetchall()
            cursor.execute(sql_select_forsalework_price_query, work_param)
            fs_result = cursor.fetchall()
            total_asking_price = 0.00 if fs_result[0][0] == None else tabulate(pd.Series(fs_result), tablefmt="plain", showindex=False)
            
            # close cursor before table generation
            cursor.close()
            
        # User inputs invalid collector name or not their name
        else:
            print("Failed to get record from table - Name Invalid.")
            return
            
            
        # Format tables
        coll_cols = ["Last Name", "First Name", "Street", "City", "State", "Zip", "Area Code", "Telephone #"]
        sold_cols = ["Title", "Date Listed", "Type", "Medium", "Style", "Year", "Asking Price", "Sell Price", "Date Sold"]
        return_cols = ["Title", "Date Listed", "Type", "Medium", "Style", "Year", "Asking Price", "Date Returned"]
        for_sale_cols = ["Title", "Date Listed", "Type", "Medium", "Style", "Year", "Asking Price"]

        coll_table = pd.DataFrame(coll_record, columns=coll_cols)
        sold_table = pd.DataFrame(sold, columns=sold_cols)
        returned_table = pd.DataFrame(returned, columns=return_cols)
        for_sale_table = pd.DataFrame(for_sale, columns=for_sale_cols)

                
        # Make table look nice and print
        pd.set_option('display.max_colwidth', None) 
        pd.set_option('display.expand_frame_repr', False)  
        print("Date of Report: ", datetime.now().strftime("%m-%d-%Y"))
        print(tabulate(coll_table, headers=coll_cols, tablefmt='github', showindex=False), "\n")
        
        print("Works Sold:")
        print(tabulate(sold_table, headers=sold_cols, tablefmt='github', showindex=False), "\n")
        print("Total Sale Price: ", total_sale, "\n")
        
        print("Works Returned:")
        print(tabulate(returned_table, headers=return_cols, tablefmt='github', showindex=False), "\n")
        
        print("Works For Sale:")
        print(tabulate(for_sale_table, headers=for_sale_cols, tablefmt='github', showindex=False), "\n")
        print("Total Asking Price: ", total_asking_price, "\n")


    except mysql.connector.Error as error:
        print("Failed to get record from MySQL table: {}. Closing connection".format(error))

# 10 Works for Sale - here: 5
def works_for_sale_report(connection): # DOCSTRING UNFINISHED
    """"""
    
    print("Hey! Welcome to the 'For Sale' Works Report! \n")
    
    cursor = connection.cursor()
    
    try:
        sql_select_query = """
            SELECT 
            	aw.workTitle, 
        		CONCAT(a.firstName, " ", a.lastName) AS ArtistName,
                aw.workType, 
                aw.workMedium, 
                aw.workStyle, 
                ot.OwnerName,

                aw.askingPrice, 
                aw.dateShown, 
                aw.dateListed
        	FROM Artwork aw, OwnerTableNotSold ot, Artist a
        		WHERE ot.artworkId=aw.artworkId
        		AND a.ArtistId=aw.artistId
        		AND aw.status="for sale";
            """
        # Aggregate query for total asking price
        sql_select_sum_query = """
            SELECT SUM(askingPrice) 
            FROM Artwork aw, OwnerTableNotSold ot, Artist a
        		WHERE ot.artworkId=aw.artworkId
        		AND a.ArtistId=aw.artistId
                AND aw.status="for sale";
            """
        # set variable in query & fetch result
        cursor.execute(sql_select_query)
        for_sale_record = cursor.fetchall()
        cursor.execute(sql_select_sum_query)
        total_asking_price = tabulate(pd.Series(cursor.fetchall()), tablefmt="plain", showindex=False)
        
        # define table
        cols = ["Title", "Artist", "Type", "Medium", "Style", "Owner Name", "Asking Price", "Date Shown", "Date Listed"]
        for_sale_works = pd.DataFrame(for_sale_record, columns=cols)
           
        # make table readable
        pd.set_option('display.max_colwidth', None)
        pd.set_option('display.expand_frame_repr', False)  
        print("Date of Report: ", datetime.now().strftime("%m-%d-%Y"))
        print(tabulate(for_sale_works, headers=cols, tablefmt='github', showindex=False))
        print("\n")
        
        print("Total Asking Price: ", total_asking_price, "\n")


    except mysql.connector.Error as error:
        print("Failed to get record from MySQL table: {}. Closing connection".format(error))

# 11 Sales This Week - here: 6
def weekly_sales_report(connection, role=default_role, is_all_weeks=False): # DOCSTRING UNFINISHED
    """Need to change it so Salesperson is not 'table data' but rather 'table name'
    ONLY OWNER SHOULD SEE ALL SALESPERSON'S REPORTS
    """
    # Make sure to check if role is appropriate
    if role not in ["db_admin", "gallery owner"]:
        print("Failed to access report: {}.".format(role_error.format(role)))
        return 
    
    print("Hey! Welcome to the Given-Period Sales Report! Hopefully you're supposed to have access. \n")
    
    # establish connectino to server for sql cmds
    cursor = connection.cursor()

    print("\n Please type the following date in the format: yyyy-mm-dd ")
    # if a specific week (weekly-sales)
    if not is_all_weeks:
        end_week_inp = input("\n Please indicate the end-period of the week: ")
        end_pd_str = datetime.now().strftime("%Y-%m-%d") if end_week_inp == "" else end_week_inp
        
        
        # we'll need time variables to perform subtraction for weeks
        end_week_time = datetime.strptime(end_pd_str, "%Y-%m-%d")
        
        # retrive beginning of week
        start_pd_str = (end_week_time - timedelta(days=7)).strftime("%Y-%m-%d")
            
    # general period
    else:
        start_inp = input("\n Please indicate start date (can be null): ")
        start_pd_str = "0000-00-00" if start_inp == "" else start_inp
        
        end_inp = input("\n Please indicate end date (otherwise, current date): ")
        end_pd_str = datetime.now().strftime("%Y-%m-%d") if end_inp == "" else end_inp
    
    
    week_param = (start_pd_str, end_pd_str)
    
    try:
        sql_select_query = """
            SELECT 
            	SalespersonName,
                ArtistName,
                workTitle,
                OwnerName,
                BuyerName,
                saleDate,
                salePrice,
                Commission
            FROM WeeklySales
                WHERE saleDate BETWEEN %s AND %s;
            """
            
        sql_select_sum_query = """
            SELECT 
                SalespersonName,
                SUM(salePrice), 
                SUM(Commission)
            FROM WeeklySales
                WHERE saleDate BETWEEN %s AND %s
                GROUP BY SalespersonName;
            """
            
        sql_select_total_query = """
            SELECT
                SUM(salePrice) + SUM(Commission) as AllSales
            FROM WeeklySales
                WHERE saleDate BETWEEN %s AND %s;;
            """
            
        # set variable in query & fetch result
        cursor.execute(sql_select_query, week_param)
        sales_record = cursor.fetchall()
        
        cursor.execute(sql_select_sum_query, week_param)
        total_by_person_record = cursor.fetchall()
        
        cursor.execute(sql_select_total_query, week_param)
        week_sales_res = cursor.fetchall()
        total_week_sales = 0.0 if week_sales_res[0][0] == None else tabulate(pd.Series(week_sales_res), tablefmt="plain", showindex=False)

        # close cursor
        cursor.close()

        # define table
        sales_cols = ["Salesperson", "Artist", "Title", "Owner", "Buyer", "Sale Date", "Selling Price", "Commission"]
        sales_table = pd.DataFrame(sales_record, columns=sales_cols)
        
        total_by_person_cols = ["Salesperson", "Total Sale Price", "Total Commission"]
        total_by_person = pd.DataFrame(total_by_person_record, columns=total_by_person_cols)  
           
        # make table readable
        pd.set_option('display.max_colwidth', None)
        pd.set_option('display.expand_frame_repr', False)  
        print("Sales for the week of: ", end_pd_str)
        print(tabulate(sales_table, headers=sales_cols, tablefmt='github', showindex=False))
        print("\n")
        
        print(tabulate(total_by_person, headers=total_by_person_cols, tablefmt='github', showindex=False))
        print("\n")
        
        print("Total of all Sales for Week: ", total_week_sales, "\n")

    except mysql.connector.Error as error:
        print("Failed to get record from MySQL table: {}. Closing connection".format(error))
        
# 11.5 Salesperson-Specific Sales This Week - here: 7  (af)
def salesperson_sales_report(connection, person, role=default_role, is_all_weeks=True): # DOCSTRING UNFINISHED
    """
    USE THIS FOR SALESPERSON ROLE OR IF OWNER WANTS ONLY SPECIFIC SALESPERSON
    """
    if role not in ["db_admin", "gallery owner", "salesperson"]:
        print("Failed to access report: {}.".format(role_error.format(role)))
        return   
    
    print("Hey! Welcome to the Specific Salesperson Report! Hopefully you're supposed to have access. \n")
    
    cursor = connection.cursor()
    
     # Otherwise, empty table now means no data given parameters excluding name
        
    try:
        if person!=None:
            print("\n Please type the following date in the format: yyyy-mm-dd ")
            # if a specific week (weekly-sales)
            if not is_all_weeks:
                end_week_inp = input("\n Please indicate the end-period of the week: ")
                end_pd_str = datetime.now().strftime("%Y-%m-%d") if end_week_inp == "" else end_week_inp
                
                
                # we'll need time variables to perform subtraction for weeks
                end_week_time = datetime.strptime(end_pd_str, "%Y-%m-%d")
                
                # retrive beginning of week
                start_pd_str = (end_week_time - timedelta(days=7)).strftime("%Y-%m-%d")
                    
            # general period
            else:
                start_inp = input("\n Please indicate start date (can be null): ")
                start_pd_str = "0000-00-00" if start_inp == "" else start_inp
                
                end_inp = input("\n Please indicate end date (otherwise, current date): ")
                end_pd_str = datetime.now().strftime("%Y-%m-%d") if end_inp == "" else end_week_inp
            
            
            week_param = (start_pd_str, end_pd_str, person)
            sql_select_query = """
                SELECT 
                	SalespersonName,
                    ArtistName,
                    workTitle,
                    OwnerName,
                    BuyerName,
                    saleDate,
                    salePrice,
                    Commission
                    
                FROM WeeklySales
                    WHERE saleDate BETWEEN %s AND %s
                    AND SalespersonName=%s;                
                """
                
            sql_select_sum_query = """
                SELECT 
                    SalespersonName,
                    SUM(salePrice), 
                    SUM(Commission)
                    
                FROM WeeklySales
                    WHERE saleDate BETWEEN %s AND %s
                    AND SalespersonName=%s;            
                """
                
            sql_select_total_query = """
                SELECT
                    SUM(salePrice) + SUM(Commission) as AllSales
                FROM WeeklySales
                    WHERE saleDate BETWEEN %s and %s
                    AND SalespersonName=%s; 
                """
                
            # set variable in query & fetch result
            cursor.execute(sql_select_query, week_param)
            sales_record = cursor.fetchall()
            
            cursor.execute(sql_select_sum_query, week_param)
            total_by_person_record = cursor.fetchall()
            
            cursor.execute(sql_select_total_query, week_param)
            week_sales_res = cursor.fetchall()
            total_week_sales = 0.0 if week_sales_res[0][0] == None else tabulate(pd.Series(week_sales_res), tablefmt="plain", showindex=False)
    
            # close cursor
            cursor.close()
    
            # define table
            sales_cols = ["Salesperson", "Artist", "Title", "Owner", "Buyer", "Sale Date", "Selling Price", "Commission"]
            sales_table = pd.DataFrame(sales_record, columns=sales_cols)
            
            total_by_person_cols = ["Salesperson", "Total Sale Price", "Total Commission"]
            total_by_person = pd.DataFrame(total_by_person_record, columns=total_by_person_cols)  
               
            # make table readable
            pd.set_option('display.max_colwidth', None)
            pd.set_option('display.expand_frame_repr', False)  
            print("Sales for the week of: ", datetime.now().strftime("%m-%d-%Y"))
            print(tabulate(sales_table, headers=sales_cols, tablefmt='github', showindex=False))
            print("\n")
            
            print(tabulate(total_by_person, headers=total_by_person_cols, tablefmt='github', showindex=False))
            print("\n")
            
            print("Total of all Sales for Week: ", total_week_sales, "\n")
        
        # User inputs invalid collector name or not their name
        else:
            print("Failed to get record from table - Name Invalid.")
            return

    except mysql.connector.Error as error:
        print("Failed to get record from MySQL table: {}. Closing connection".format(error))

# 12 Aged/Depreciated Artwork (Artwork Held Over Six Months) - here: 8
def aged_artwork_report(connection, role=default_role): 
    """ Returns a report of any artwork that is over 6 months old. Only accessable by owner
    to determine if they should contact owner of artwork to either return the work, or keep it
    for sale for longer. Includes date of report.
    ONLY OWNER SHOULD SEE ALL ACTIVE ARTISTS
    """
    if role not in ["db_admin", "gallery owner"]:
        print("Failed to access report: {}.".format(role_error.format(role)))
        return 
    
    print("Hey! Welcome to the Aged Artwork Report! Hopefully you're supposed to have access. \n")
    
    cursor = connection.cursor()

    try:        
        six_months_ago = (datetime.now() - timedelta(days=6*30)).strftime("%Y-%m-%d")
        sql_select_query = """
            SELECT 
            	ot.OwnerName, 
             	ot.OwnerTelephone, 
                CONCAT(a.firstName, " ", a.lastName) AS ArtistName, 
                workTitle, 
                dateListed, 
                askingPrice
            FROM Artwork aw, Artist a, OwnerTableNotSold ot
            	WHERE ot.ArtworkId=aw.artworkId
               	AND a.ArtistId=aw.artistId
                   
                AND aw.status="for sale"
                AND dateListed <= %s;
            """
        # set variable in query
        cursor.execute(sql_select_query, (six_months_ago, ))

        # fetch result
        record = cursor.fetchall()
        
        # close cursor
        cursor.close()
        
        # define table
        cols = ["Owner Name", "Owner Telephone", "Artist Name", "Work Title", "Date Listed", "Asking Price"]
        artist_table = pd.DataFrame(record, columns=cols)
           
        # make table readable
        pd.set_option('display.max_colwidth', None)
        pd.set_option('display.expand_frame_repr', False)  
        print("Date of Report: ", datetime.now().strftime("%m-%d-%Y"))
        print(tabulate(artist_table, headers=cols, tablefmt='github', showindex=False))
        print("\n")

    except mysql.connector.Error as error:
        print("Failed to get record from MySQL table: {}. Closing connection".format(error))
    
# 13 Art Show Report - here: 9
def artshow_report(connection): # unfinished docstring
    """xxx two queries: generic detail, """   
    
    print("Hey! Welcome to the Artshow Report! \n")
    
    cursor = connection.cursor()
    
    try:       
        # Specifically, to grab each show's unique attributes
        sql_given_show_query = """
            SELECT 
            	ash.showTitle, 
                ash.showOpeningDate, 
                ash.showClosingDate, 
                CONCAT(FeaturedArtists.firstName, " ", FeaturedArtists.lastName) AS "Featured Artist", 
                ash.showTheme
            FROM ArtShow ash
            LEFT JOIN FeaturedArtists ON FeaturedArtists.showTitle=ash.showTitle;
            """
            
        # Now, we need to grab each shows artworks:
        sql_artwork_show_query = """
            SELECT
                ash.showTitle,
                CONCAT(a.firstName, " ", a.lastName) AS Artist, 
            	aw.workTitle, 
                aw.askingPrice, 
                aw.status 
            FROM Artist a, Artwork aw, ShownIn si, ArtShow ash
            # Don't drop tables without featured artists
            #LEFT JOIN FeaturedArtists ON FeaturedArtists.showTitle=ash.showTitle
            	WHERE aw.artworkId=si.artworkId
                AND a.ArtistId=aw.artistId
                AND ash.showTitle=si.showTitle
                
                # Make sure artwork isn't returned
                AND (status="sold" or status="for sale");
            """
        # set variable in query
        cursor.execute(sql_given_show_query)
        show_record = cursor.fetchall()
        
        cursor.execute(sql_artwork_show_query)
        artwork_record = cursor.fetchall()
        
        # don't leave cursor open
        cursor.close()
        
        # define table
        show_cols = ["Show Title", "Opening Date", "Closing Date", "Featured Artist", "Theme"]
        show_table = pd.DataFrame(show_record, columns=show_cols)
        
        work_cols = ["Show Title", "Artist", "Title", "Asking Price", "Status"]
        indexless_cols = ["Artist", "Title", "Asking Price", "Status"]
        work_table = pd.DataFrame(artwork_record, columns=work_cols)
           
        # make table readable
        pd.set_option('display.max_colwidth', None)
        pd.set_option('display.expand_frame_repr', False)  
        print("Date of Report: ", datetime.now().strftime("%m-%d-%Y"))
        # print(tabulate(artist_table, headers=cols, tablefmt='github', showindex=False))
        # print("\n")
        #print(show_table)
        
        for show_index in show_table.index:
            show_title = show_table.iloc[show_index]["Show Title"]
            relevant_artwork = work_table[work_table["Show Title"]==show_title].drop(columns=["Show Title"])
            
            print(tabulate(show_table.iloc[[show_index]], headers=show_cols, tablefmt='simple', showindex=False))
            print("\n")
            print(tabulate(relevant_artwork, headers=indexless_cols, tablefmt='github', showindex=False))
            print("\n\n")

    except mysql.connector.Error as error:
        print("Failed to get record from MySQL table: {}. Closing connection".format(error))
    
    