--
-- PostgreSQL database dump
--

\restrict QdOaupVJFSeNLdCd0QdrkSxLJPzdMKt1pouZ3Nbm8Sw5MNgLWcRHVDWUVJL3ZzL

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

-- Started on 2026-12-04 19:34:21

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 228 (class 1259 OID 33109)
-- Name: developer; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.developer (
    developerid integer NOT NULL,
    developername character varying(100) NOT NULL
);


ALTER TABLE public.developer OWNER TO postgres;

--
-- TOC entry 227 (class 1259 OID 33108)
-- Name: developer_developerid_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.developer_developerid_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.developer_developerid_seq OWNER TO postgres;

--
-- TOC entry 5080 (class 0 OID 0)
-- Dependencies: 227
-- Name: developer_developerid_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.developer_developerid_seq OWNED BY public.developer.developerid;


--
-- TOC entry 230 (class 1259 OID 33134)
-- Name: developer_game; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.developer_game (
    developerid integer NOT NULL,
    gameid integer NOT NULL
);


ALTER TABLE public.developer_game OWNER TO postgres;

--
-- TOC entry 222 (class 1259 OID 33061)
-- Name: game; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.game (
    gameid integer NOT NULL,
    title character varying(100) NOT NULL,
    releasedate date NOT NULL,
    description text
);


ALTER TABLE public.game OWNER TO postgres;

--
-- TOC entry 221 (class 1259 OID 33060)
-- Name: game_gameid_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.game_gameid_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.game_gameid_seq OWNER TO postgres;

--
-- TOC entry 5081 (class 0 OID 0)
-- Dependencies: 221
-- Name: game_gameid_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.game_gameid_seq OWNED BY public.game.gameid;


--
-- TOC entry 229 (class 1259 OID 33117)
-- Name: game_genre; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.game_genre (
    gameid integer NOT NULL,
    genreid integer NOT NULL
);


ALTER TABLE public.game_genre OWNER TO postgres;

--
-- TOC entry 226 (class 1259 OID 33098)
-- Name: genre; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.genre (
    genreid integer NOT NULL,
    genrename character varying(100) NOT NULL
);


ALTER TABLE public.genre OWNER TO postgres;

--
-- TOC entry 225 (class 1259 OID 33097)
-- Name: genre_genreid_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.genre_genreid_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.genre_genreid_seq OWNER TO postgres;

--
-- TOC entry 5082 (class 0 OID 0)
-- Dependencies: 225
-- Name: genre_genreid_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.genre_genreid_seq OWNED BY public.genre.genreid;


--
-- TOC entry 224 (class 1259 OID 33073)
-- Name: review; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.review (
    reviewid integer NOT NULL,
    rating integer NOT NULL,
    comment text,
    reviewdate date NOT NULL,
    userid integer NOT NULL,
    gameid integer NOT NULL,
    CONSTRAINT review_rating_check CHECK (((rating >= 1) AND (rating <= 5)))
);


ALTER TABLE public.review OWNER TO postgres;

--
-- TOC entry 223 (class 1259 OID 33072)
-- Name: review_reviewid_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.review_reviewid_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.review_reviewid_seq OWNER TO postgres;

--
-- TOC entry 5083 (class 0 OID 0)
-- Dependencies: 223
-- Name: review_reviewid_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.review_reviewid_seq OWNED BY public.review.reviewid;


--
-- TOC entry 220 (class 1259 OID 33046)
-- Name: users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users (
    userid integer NOT NULL,
    username character varying(50) NOT NULL,
    email character varying(50) NOT NULL,
    password character varying(300) NOT NULL
);


ALTER TABLE public.users OWNER TO postgres;

--
-- TOC entry 219 (class 1259 OID 33045)
-- Name: users_userid_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.users_userid_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.users_userid_seq OWNER TO postgres;

--
-- TOC entry 5084 (class 0 OID 0)
-- Dependencies: 219
-- Name: users_userid_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.users_userid_seq OWNED BY public.users.userid;


--
-- TOC entry 4888 (class 2604 OID 33112)
-- Name: developer developerid; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.developer ALTER COLUMN developerid SET DEFAULT nextval('public.developer_developerid_seq'::regclass);


--
-- TOC entry 4885 (class 2604 OID 33064)
-- Name: game gameid; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.game ALTER COLUMN gameid SET DEFAULT nextval('public.game_gameid_seq'::regclass);


--
-- TOC entry 4887 (class 2604 OID 33101)
-- Name: genre genreid; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.genre ALTER COLUMN genreid SET DEFAULT nextval('public.genre_genreid_seq'::regclass);


--
-- TOC entry 4886 (class 2604 OID 33076)
-- Name: review reviewid; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.review ALTER COLUMN reviewid SET DEFAULT nextval('public.review_reviewid_seq'::regclass);


--
-- TOC entry 4884 (class 2604 OID 33049)
-- Name: users userid; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users ALTER COLUMN userid SET DEFAULT nextval('public.users_userid_seq'::regclass);


--
-- TOC entry 5072 (class 0 OID 33109)
-- Dependencies: 228
-- Data for Name: developer; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.developer (developerid, developername) FROM stdin;
1	Mojang Studios
2	FromSoftware
3	Valve
4	ConcernedApe
5	Supergiant Games
\.


--
-- TOC entry 5074 (class 0 OID 33134)
-- Dependencies: 230
-- Data for Name: developer_game; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.developer_game (developerid, gameid) FROM stdin;
1	1
2	2
3	3
4	4
5	5
\.


--
-- TOC entry 5066 (class 0 OID 33061)
-- Dependencies: 222
-- Data for Name: game; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.game (gameid, title, releasedate, description) FROM stdin;
1	Minecraft	2011-11-18	Sandbox survival game
2	Elden Ring	2022-02-25	Open world action RPG
3	Portal 2	2011-04-19	Puzzle adventure game
4	Stardew Valley	2016-02-26	Farming simulation game
5	Hades	2020-09-17	Action roguelike game
\.


--
-- TOC entry 5073 (class 0 OID 33117)
-- Dependencies: 229
-- Data for Name: game_genre; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.game_genre (gameid, genreid) FROM stdin;
1	4
1	5
2	1
2	2
3	3
3	5
4	4
5	1
\.


--
-- TOC entry 5070 (class 0 OID 33098)
-- Dependencies: 226
-- Data for Name: genre; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.genre (genreid, genrename) FROM stdin;
1	Action
2	RPG
3	Puzzle
4	Simulation
5	Adventure
\.


--
-- TOC entry 5068 (class 0 OID 33073)
-- Dependencies: 224
-- Data for Name: review; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.review (reviewid, rating, comment, reviewdate, userid, gameid) FROM stdin;
1	5	Really fun and easy to keep coming back to.	2026-11-01	1	1
2	5	One of my favorite RPGs.	2026-11-02	2	2
3	4	Great puzzles and story.	2026-11-02	3	3
4	5	Very relaxing game.	2026-11-03	4	4
5	4	Combat feels really smooth.	2026-11-03	5	5
6	4	Still fun after all these years.	2026-11-04	2	1
7	5	Hard but worth playing.	2026-11-04	3	2
\.


--
-- TOC entry 5064 (class 0 OID 33046)
-- Dependencies: 220
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.users (userid, username, email, password) FROM stdin;
1	andrei	andrei@example.com	demo_hash_1
2	liam	liam@example.com	demo_hash_2
3	alex	alex@example.com	demo_hash_3
4	maya	maya@example.com	demo_hash_4
5	jordan	jordan@example.com	demo_hash_5
\.


--
-- TOC entry 5085 (class 0 OID 0)
-- Dependencies: 227
-- Name: developer_developerid_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.developer_developerid_seq', 5, true);


--
-- TOC entry 5086 (class 0 OID 0)
-- Dependencies: 221
-- Name: game_gameid_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.game_gameid_seq', 5, true);


--
-- TOC entry 5087 (class 0 OID 0)
-- Dependencies: 225
-- Name: genre_genreid_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.genre_genreid_seq', 5, true);


--
-- TOC entry 5088 (class 0 OID 0)
-- Dependencies: 223
-- Name: review_reviewid_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.review_reviewid_seq', 7, true);


--
-- TOC entry 5089 (class 0 OID 0)
-- Dependencies: 219
-- Name: users_userid_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.users_userid_seq', 5, true);


--
-- TOC entry 4909 (class 2606 OID 33140)
-- Name: developer_game developer_game_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.developer_game
    ADD CONSTRAINT developer_game_pkey PRIMARY KEY (developerid, gameid);


--
-- TOC entry 4905 (class 2606 OID 33116)
-- Name: developer developer_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.developer
    ADD CONSTRAINT developer_pkey PRIMARY KEY (developerid);


--
-- TOC entry 4907 (class 2606 OID 33123)
-- Name: game_genre game_genre_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.game_genre
    ADD CONSTRAINT game_genre_pkey PRIMARY KEY (gameid, genreid);


--
-- TOC entry 4897 (class 2606 OID 33071)
-- Name: game game_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.game
    ADD CONSTRAINT game_pkey PRIMARY KEY (gameid);


--
-- TOC entry 4901 (class 2606 OID 33107)
-- Name: genre genre_genrename_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.genre
    ADD CONSTRAINT genre_genrename_key UNIQUE (genrename);


--
-- TOC entry 4903 (class 2606 OID 33105)
-- Name: genre genre_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.genre
    ADD CONSTRAINT genre_pkey PRIMARY KEY (genreid);


--
-- TOC entry 4899 (class 2606 OID 33086)
-- Name: review review_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.review
    ADD CONSTRAINT review_pkey PRIMARY KEY (reviewid);


--
-- TOC entry 4891 (class 2606 OID 33059)
-- Name: users users_email_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_email_key UNIQUE (email);


--
-- TOC entry 4893 (class 2606 OID 33055)
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (userid);


--
-- TOC entry 4895 (class 2606 OID 33057)
-- Name: users users_username_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_username_key UNIQUE (username);


--
-- TOC entry 4914 (class 2606 OID 33141)
-- Name: developer_game developer_game_developerid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.developer_game
    ADD CONSTRAINT developer_game_developerid_fkey FOREIGN KEY (developerid) REFERENCES public.developer(developerid);


--
-- TOC entry 4915 (class 2606 OID 33146)
-- Name: developer_game developer_game_gameid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.developer_game
    ADD CONSTRAINT developer_game_gameid_fkey FOREIGN KEY (gameid) REFERENCES public.game(gameid);


--
-- TOC entry 4912 (class 2606 OID 33124)
-- Name: game_genre game_genre_gameid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.game_genre
    ADD CONSTRAINT game_genre_gameid_fkey FOREIGN KEY (gameid) REFERENCES public.game(gameid);


--
-- TOC entry 4913 (class 2606 OID 33129)
-- Name: game_genre game_genre_genreid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.game_genre
    ADD CONSTRAINT game_genre_genreid_fkey FOREIGN KEY (genreid) REFERENCES public.genre(genreid);


--
-- TOC entry 4910 (class 2606 OID 33092)
-- Name: review review_gameid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.review
    ADD CONSTRAINT review_gameid_fkey FOREIGN KEY (gameid) REFERENCES public.game(gameid);


--
-- TOC entry 4911 (class 2606 OID 33087)
-- Name: review review_userid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.review
    ADD CONSTRAINT review_userid_fkey FOREIGN KEY (userid) REFERENCES public.users(userid);


-- Completed on 2026-12-04 19:34:21

--
-- PostgreSQL database dump complete
--

\unrestrict QdOaupVJFSeNLdCd0QdrkSxLJPzdMKt1pouZ3Nbm8Sw5MNgLWcRHVDWUVJL3ZzL

