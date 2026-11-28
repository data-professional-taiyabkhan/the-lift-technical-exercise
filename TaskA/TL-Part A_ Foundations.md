**1\. Getting a change shipped.** You have made a change on your laptop that fixes a bug. Describe the steps you would take to get that change onto the main branch and into the hands of users, from the moment you finish typing to the moment it is live. Name the commands or actions at each step.

*I would first run commands such as **git status** and **git diff** to check the changes, then initialise a feature branch of the GitHub repository if I haven’t done it already (**git switch \-c fix/description**), and then run the necessary checks and commit it with the commit message using the command **git add .** & **git commit \-m “commit message,”** and then push it with **git push \-u origin fix/description**, and open a pull request, wait for any CI checks & then review and merge it. Let the deployment pipeline release**.** Watch for live logs and errors.*

**2\. Secrets.** Supabase gives us two keys: a public one meant for the browser, and a service key that bypasses all row-level security. Why must the service key never appear anywhere in the React frontend? Where should it live instead? And if you discovered it had been committed to the repository last week, what would you do?

*It should always be in a .env file on your desktop (make sure you have a .gitignore file in the project and you list this .env there so it doesn’t get accidentally committed) or in the environment variables wherever it is needed to run the code, be it Vercel, Render, or any other provider. It is important to keep this key secure because, if not, anyone can use it to bypass security, access our database, and steal sensitive information. If it has been committed accidentally, the first thing I would do is rotate the key immediately, make a new key, start using it, and replace the old key.*

**3\. Environments.** We run the same codebase in development, staging and production. Explain what an environment variable is and why we use them rather than putting values directly in the code. What is the `.gitignore` file for, and what would you expect to find in it on this project?

*Environment variables are the necessary values of certain variables that we need to run our project in different stages such as staging, development & production; it contains some secret keys, but not every value in an environment variable is a secret key. Some are those that need to be hidden from any commits or any frontend, such as the secret anon key of our database that lets us access the information stored there, or it could be the api key of a certain service provider such as OpenAI for integrating any OpenAI model, or a Stripe key to integrate a payment model. We use environment variables for two reasons:*

* ***Ease of Reuse:** Normally, these keys are quite long and hard to remember, so you need to keep copying and pasting them wherever you want to use them, and it shows as random characters that you need to keep in your code wherever needed, which makes the code look ugly*  
* ***Security:** The values of these variables are kept secret so that no one else sees them, as explained in the previous response. People who have access to these values can misuse them. Imagine someone uses your open ai api key for a month, and you receive a bill for that at the end.*

*.gitignore is a file that contains a list of files we need to ignore when we push the code to GitHub. It also contains files like the .env environment variables file and dependency folders such as node\_modules/.*

**4\. HTTP.** Explain briefly what these status codes mean: 200, 400, 401, 403, 404, 500\. Then tell us which one the API should return when a logged-in teacher requests the check-ins for a class that belongs to a different school, and why that one rather than 404\.

* *200 \- means everything is okay*  
* *400 \- means not a valid request*  
* *401 & 403 \- for these I am not quite sure, but I think it means something with unauthorise access and all, but I would read about it after this test.*  
* *404 \- not found*  
* *500 \- something went wrong, like an unexpected server error or the system is down or something*

*I am not sure the which exact one bit it would be one of these two 401 or 403, I will see the difference between these two learn about it and let you know the answer in our meeting next week.*

**5\. Tracing a request.** A child taps "submit" on a check-in in the browser. Describe what happens next, in order, until they see a confirmation on screen. Mention every system you think is involved. Guess where you are unsure and say that you are guessing.

*Assuming the child clicks the submit button after filling in a form or a child checking in, and as the child clicks the submit button, the browser sends a request to an endpoint that validates the input in the form, and I would guess that endpoint uses Supabase Auth to check if the user is allowed to submit for that child. It validates the request, writes the data to Postgres, and waits for the request to succeed. Then display the confirmation if succeed and if failed then it shows an error message.* 

**6\. SQL.** Two tables:

```
children(id, pseudonym, school_id, year_group)
check_ins(id, child_id, created_at, mood_score, note)
```

Write a query that returns the pseudonym and the number of check-ins for every child in school 42 who has checked in at least once in the last seven days, with the most active child first.

*SELECT c.pseudonym, checkin\_counts.checkins*  
*FROM (*  
	*SELECT child\_id, COUNT (\*) AS checkins*  
	*FROM check\_ins*  
	*WHERE created\_at \>= NOW() \- INTERVAL '7 days'*   
	*GROUP BY child\_id*  
*) AS checkin\_counts*  
*JOIN children c ON c.id \= checkin\_counts.child\_id*  
*WHERE c.school\_id \= 42*  
*ORDER BY checkin\_counts.checkins DESC;*  
**7\. Caching.** In plain terms, what problem does Redis solve for a web application? Give one thing in The Lift you think would be sensible to cache, and one thing you would never cache. Explain both choices.

*Caching is I believe storing or saving frequently used data to application can load and work quickly, like most websites do in chrome and Honestly, I have never heard of Redis before, but it would be one of the first few things I would learn and really excited to learn about these tools. At this moment, I don’t think I have enough background on how things work at The Lift to answer, especially since I can’t answer as I haven’t seen the product working at the moment.*

**8\. Judgement.** While debugging a failure in production, you open the application logs and see a child's real first name and their check-in notes printed there. What do you do, in what order, and who do you tell? There is more than one reasonable answer here. We are interested in your instincts.

*I would immediately tell the lead in this role, I believe, who would be the CTO, and I would take the safe and authorized steps to stop further logging and limit access to affected logs, and wait for further instruction from the team.*