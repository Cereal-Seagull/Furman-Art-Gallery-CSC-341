# -*- coding: utf-8 -*-
"""
Created on Tue Apr 15 12:07:16 2025

@author: William Zoeller
"""
from utils.utils import name_authent, artwork_check

# modules needed for all reports
try:
    import pandas as pd
except ImportError:
    ImportError("Pandas not installed. Please refer to documentation for installation.")    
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
    from datetime import datetime
except ImportError:
    raise ImportError("datetime not installed. Refer to the documentation for installation.")

# 14 Finding tailored artwork (1)
def work_finder(connection):#, artist_name=None, art_type=None, medium=None, style=None): # docstring unfinished
    """
    """
    print("Hello! This is the Tailored Artwork transaction. Please answer the given questions to find the history of your desired work of art. \n")
    artist_fname = input("What is the first name of the artist you're searching for? ")
    artist_lname = input("Last name? ")
    artist_lst = name_authent(connection, artist_fname, artist_lname, "artist")
    if artist_lst == "Failed Authentication":
        print("Oops, let's presume there is no artist name. ")
        artist_name = "NULL"
    else:
        artist_fname = artist_lst[1]
        artist_lname = artist_lst[2]
        artist_name = artist_lst[0]
    art_type = input("Now, what type of art are you looking for? ")
    art_type = "NULL" if art_type == "" else art_type
    medium = input("What medium are you looking for? ")
    medium = "NULL" if medium == "" else medium
    style = input("Finally, what style of art are you looking for? ")
    style = "NULL" if style == "" else style
    
    try:
        
        cursor = connection.cursor()
        parameters = ()
        sql_select_query =  """
                            SELECT 
                                b.workTitle, 
                                CONCAT(a.firstName, " ", a.lastName) as ArtistName, 
                                b.workMedium, 
                                b.workStyle, 
                                b.workType, 
                                b.askingPrice 
                            FROM Artist a, Artwork b 
                                WHERE a.ArtistId=b.artistId
                                AND b.status = "for sale"
                            """
        
        if artist_name != "NULL":
            #artist_name = artist_name.split(" ")
            sql_prefix =    """    
                            SET @artistID = (
                                            SELECT ArtistId 
                                            FROM Artist 
                                                WHERE firstName = %s 
                                                AND lastName = %s
                                            );
                            """
            cursor.execute(sql_prefix, (artist_fname, artist_lname,))
            sql_select_query += """
                                AND b.ArtistId = @artistID
                                """
            #sql_select_query = sql_prefix + sql_select_query
            # parameters += artist_fname,
            # parameters += artist_lname,

        if art_type != "NULL":
            sql_select_query += """
                                AND b.workType = %s
                                """
            parameters += (art_type,)

        if medium != "NULL":
            sql_select_query += """
                                AND b.workMedium = %s
                                """
            parameters += (medium,)

        if style != "NULL":
            sql_select_query += """
                                AND b.workStyle = %s
                                """
            parameters += (style,)

        sql_select_query += """;"""
        cursor.execute(sql_select_query, parameters)
        record = cursor.fetchall()
        
    except mysql.connector.Error as error:
        print("Failed to write to MySQL table: {}".format(error))

    # define table
    cols = ["Work Title", "Artist", "Type", "Medium", "Style", "Price"]
    table = pd.DataFrame(record, columns=cols)
       
    # make table readable
    pd.set_option('display.max_colwidth', None)
    pd.set_option('display.expand_frame_repr', False)  
    print("Date of Transaction: ", datetime.now().strftime("%m-%d-%Y"))
    print(tabulate(table, headers=cols, tablefmt='github', showindex=False))
    print("\n")

# 15 History of given work (2)
def work_history(connection):#, artist_fname, artist_lname, title): # docstring unfinished
    """
    """
    print("Hello! This is the Work History transaction. Please answer the given questions to find the history of your desired work of art. \n")
    artist_fname = input("What is the first name of the artist you're searching for? ")
    artist_lname = input("Last name? ")
    artist_lst = name_authent(connection, artist_fname, artist_lname, "artist")
    if artist_lst == "Failed Authentication":
        print("Transaction failed - Invalid Artist name. \n")
        return 
        
    artist_fname = artist_lst[1]
    artist_lname = artist_lst[2]
    title = input("Lastly, what is the title of the artwork? ")
    valid_artwork = artwork_check(connection, title)
        
    attempt = 0
    while not valid_artwork and attempt < 3:
        title = input("Please input a valid artwork title: ")
        attempt += 1
        valid_artwork = artwork_check(connection, title)
        
    if attempt >= 3 and not valid_artwork:
        print("Transaction failed: Invalid Artwork title. \n")
        return
        
    try:
        cursor = connection.cursor()

        #Checks if a sale was made on the chosen artwork
        artist_id_sql =         """
                                SELECT 
                                    ArtistId 
                                FROM Artist    
                                    WHERE firstName = %s 
                                    AND lastName = %s;
                                """
                                
        artwork_id_sql =        """
                                SELECT 
                                    artworkId 
                                FROM Artwork 
                                    WHERE artistId = %s 
                                    AND workTitle = %s;
                                """
        check_sale_sql =        """
                                SELECT 
                                    COUNT(*) 
                                FROM Sale 
                                    WHERE artworkId = %s;
                                """
        
        #Executes the previous SQL queries
        cursor.execute(artist_id_sql, (artist_fname, artist_lname))
        artist_id_res = cursor.fetchone()
        artist_id = artist_id_res[0]
        
        cursor.execute(artwork_id_sql, (artist_id, title))
        artwork_id_res = cursor.fetchone()
        artwork_id = artwork_id_res[0]
        
        cursor.execute(check_sale_sql, (artwork_id, ))
        
        #Finds the number of entries on the Sale table have to do with the chosen artwork
        sale_exists = cursor.fetchone()[0]

        # SQL Query
        # artist_id_sql =  """
        #                 SET @artistID = (
        #                     SELECT 
        #                         ArtistId 
        #                     FROM Artist 
        #                         WHERE firstName = %s 
        #                         AND lastName = %s
        #                                         );
        #                  """
        sql_select_statement =         """
                             SELECT 
                                 workYearCompleted, 
                                 workType, 
                                 workMedium, 
                                 workStyle, 
                                 workSize, 
                                 askingPrice, 
                                 dateListed, 
                                 dateReturned
                            FROM Artwork
                                WHERE artistId = {}
                                AND workTitle = %s;
                                """.format(artist_id)
        # art_id_sql =            """
        #                         SELECT 
        #                             artworkId 
        #                         FROM Artwork 
        #                             WHERE artistId = @artistID 
        #                             AND workTitle = %s;
        #                         """
        show_sql =              """
                                SELECT 
                                    showOpeningDate 
                                FROM ArtShow a, ShownIn s 
                                    WHERE a.showTitle = s.showTitle 
                                    AND s.artworkId = {};
                                """.format(artwork_id)
        # set values before running other queries
        # cursor.execute(artist_id_sql, (artist_fname, artist_lname))
        # artist_id_res = cursor.fetchall()
        # cursor.execute(art_id_sql, (title,))
        # artwork_id_res = cursor.fetchall()
        
        #If the chosen work has been sold at least once, adds an extra line to display sale information                
        if sale_exists != 0:
            sale_info_query =           """
                                        SELECT 
                                            amountRemittedToOwner,
                                            saleDate,
                                            salePrice,
                                            saleTax                                            
                                          FROM Sale 
                                          WHERE artworkId = {};
                                        """.format(artwork_id)
            cursor.execute(sale_info_query)
            sale_info_table = cursor.fetchall()
            sale_info_cols = ["Remitted to Owner", "Sale Date", "Price", "Tax"]#???
            sale_info_df = pd.DataFrame(sale_info_table, columns=sale_info_cols)
        else:
            # empty df
            sale_info_cols = ["Remitted to Owner", "Sale Date", "Price", "Tax"]#???
            sale_info_df = pd.DataFrame(columns=sale_info_cols)
            
        # grab values from sql statement and show
        cursor.execute(sql_select_statement, (title,))
        query_table = cursor.fetchall()
        
        cursor.execute(show_sql)
        show_table = cursor.fetchall()
        
        # define table   
        query_cols = ["Year Completed", "Type", "Medium", "Style", "Size", "Asking Price", "Date Listed", "Date Returned"]
        query_df = pd.DataFrame(query_table, columns=query_cols)
        
        show_cols = ["Show Opening Date"]
        show_df = pd.DataFrame(show_table, columns=show_cols)    
           
        # make table readable
        pd.set_option('display.max_colwidth', None)
        pd.set_option('display.expand_frame_repr', False)  
        
        print("Date of Report: ", datetime.now().strftime("%m-%d-%Y"))
        print(tabulate(query_df, headers=query_cols, tablefmt='github', showindex=False))
        print("\n")
        
        print(tabulate(show_df, headers=show_cols, tablefmt='github', showindex=False))
        print("\n")
        
        print(tabulate(sale_info_df, headers=sale_info_cols, tablefmt='github', showindex=False))
        print("\n")
        
        # don't leave cursor open
        cursor.close()

    except mysql.connector.Error as error:
        print("Failed to write to MySQL table: {}".format(error)) 