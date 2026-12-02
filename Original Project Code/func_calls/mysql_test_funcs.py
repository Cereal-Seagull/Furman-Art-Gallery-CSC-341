# -*- coding: utf-8 -*-
"""
Created on Wed Apr 23 17:30:50 2025

@author: William Zoeller
"""
import mysql.connector

def ret_rand_person(connection, role):
    """ Grabs a random person's name from the database given a specific role
        FOR TESTING PURPOSES ONLY - NOT TO BE USED - POTENTIAL SECURITY THREAT 
    """   

    cursor = connection.cursor()    
     
    try:
        if role=="artist":
            sql_select_query = """
                SELECT CONCAT(firstName, " ", lastName) AS Name 
                FROM Artist
                	ORDER BY RAND()
                	LIMIT 1
                """
                
        elif role == "collector":
            sql_select_query = """
                SELECT CONCAT(firstName, " ", lastName) AS Name 
                FROM Collector
                	ORDER BY RAND()
                	LIMIT 1
                """
        elif role == "salesperson":
            sql_select_query = """
                SELECT CONCAT(firstName, " ", lastName) AS Name 
                FROM Salesperson
                	ORDER BY RAND()
                	LIMIT 1
                """
                
        elif role == "buyer":
            sql_select_query = """
                SELECT CONCAT(firstName, " ", lastName) AS Name 
                FROM Buyer
                	ORDER BY RAND()
                	LIMIT 1
                """
                
        elif role == "potential customer":
            sql_select_query = """
                SELECT CONCAT(firstName, " ", lastName) AS Name 
                FROM PotentialCustomer
                	ORDER BY RAND()
                	LIMIT 1
                """
        
        # set variable in query
        cursor.execute(sql_select_query)

        # fetch result
        record = cursor.fetchall()
        
        # close cursor
        cursor.close()
           
        # make table readable
        #print(tabulate(record, headers="Name", tablefmt='github', showindex=False))
        return str(record[0][0])

    except mysql.connector.Error as error:
        print("Failed to get record from MySQL table: {}. Closing connection".format(error))