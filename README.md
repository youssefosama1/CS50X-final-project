 # Wallet
#### Video Demo:  <URL https://youtu.be/hVwK6xKRfSE>
#### Description:
This is a web-based application that allows users (not really) to add, withdraw, and transfer money, in addition to seeing the history of thier transactions and writing queries to search for them.

#### Libiraries:
I started the program by importing some function that I thought I would need from some liberaries like cs50, flask, flask_session and datetime. Additionally, I created a file to create some functions of my own in, which is functions.db. I imported the functions of this file too.
After that, I configured the application and made session use filesystem instead of cokkies. Then, I configured cs50 to use SQLite.

#### Routes:
At that point, I started creating the routes. the first route was register, in which I defined some function to check if the method used was "POST" or "GET" in order to know whether it is a form submitted or just a visit to the page. Right after, comes the -if else- condition. if the method is "POST" then, it is a new form, so we need to check for some potential errors like taken username, blank input or the like.If an error was found, the programe displays an error message to the user. Here, for the error message, i used render_template_string function instead of displaying a whole html page as was the case in finance. If there were no errors, then the programe registers the user and redirects them to the home page. And the the method was "GET", the user will simply see the register from rendered by the render_template function as a result of the else condition.

After that, I created the index route which displays the homepage for the user contaning thier cash balance and username using SQL queries like "SELECT".

Login route: here like in register I specified two potential cases depending on the method used. And if "POST", the program checks for some errors like invalide username, wrong password or others. If no errors, then it logs the user in by starting a session and redirecting them to the homepage.

Log out route: here, when the user clicks the button of log out the program clears the session and redirects them to Login.

In the history route, the programe shows the transactions history by running SQL queries on the transactions table. Moreover it allows the user to search for some specific transactions by providing some inputs like the date, the amount of money, the other party of the transactions or the type of them.

Then comes the add_cash route that allows the user to add cash and checks for errors like Invalid amounts of cash. the programe adds the cash by running SQL queries on the cash in the users table.

Then, the transfer route which works in a way that allows users to transfer money from one to another by taking the amount of cash via a form then runs SQL queries to adjute the cash balance for the sender and the receiver after checking for some errors.

And finally, thewithdraw route which allows users to withdraw some amount of cash from thier accounts and adjusts thier cash balance.

#### Templates:
- **add_cash**: Contains a form for the amount of cash.
- **history**: Contains a form for search queries in addtion to a jinja for loop for displaying the transaction history.
- **index**: For displaying the cash balance of the user and their username.
- **layout**: In the head section I included meta tags to make it look pretty on any device. And bootstrap css and java script links to use the features of it. In the body section I used a very similat nav bar to that in finance with making some adjustments to it with the help of chatGPT.
- **Login**: Contains a form with two inputs for the username and password.
- **Register**: Contains a form with three inputs for the username, password and confirmation.
- **Transfer**: Contains a form for the amount of cash and the receivers username.
- **Withdraw**: Contains a form for the amount of cash needed.

#### Functions.py:
Here i created to helper functions
- usd
- login_required chatGPT helped me with that one.

#### Flask session:
This folder is used to store the session files instead of being stored in cookies. In app.py I used os to path the files to this directory by the help of chatGPT.

#### Static:
this folder contains a css file in which i made some design for the form, inputs and buttons.

#### Requirments.txt:
- Here I included the libiraries I used
 - cs50
 - flask
 - flask_session

#### Wallet.db:
This file is for storing the database in.
