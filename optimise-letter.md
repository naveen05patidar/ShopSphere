1. Cache RSA keys

Currently har access token creation/verification par key file read ho rahi hai.

Production mein application startup par keys load karke reuse karna better rahega. Isko abhi optimization task mein rakh sakte hain.



2. print() ki jagah logging

Production applications mein Python logging module use karna better hai.

3. Resource lifecycle

connect_to_database() startup par call hoga aur close_database_connection() shutdown par.
- Startup: MongoDB connection verify + indexes create.
- Shutdown: MongoDB client close.


4. Pydantic database models introduce kar sakte hain.

5. Failure scenario: Agar User Service mein profile create ho gayi, lekin Auth DB mein credentials save nahi hue, toh orphan profile ban sakti hai.

Production mein iske liye Saga/compensation mechanism implement karenge. Abhi registration flow complete karte waqt is limitation ko document karna.

Next: Pehle ye code integrate karke apna create_credential() aur registration route share karna. Dono ka contract verify karenge.

6. Abhi User Service ka 409 Conflict bhi AuthServiceError ban raha hai. Future mein status codes ko properly map karenge, taaki duplicate identity aur service outage alag identify ho sakein.