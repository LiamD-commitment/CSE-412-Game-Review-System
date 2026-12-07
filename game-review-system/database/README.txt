Database Setup Instructions
1. Open pgAdmin and setup the PostgreSQL server similar to PHASE 2
2. Create a new database and name it game_review_system
3. Set the database owner to postgres
4. Right-click the newly created database and open PSQL Tool
5. Run these 2 following commands: 
	\set ON_ERROR_STOP on
	\i 'C:/path to/database/database.sql'
6. Replace the file path with the actual location of database.sql
7. Refresh the database and verify that all seven tables have been createds