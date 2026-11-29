
-- ORION - Database Schema
-- PostgreSQL / Supabase

-- 1. Enable pgvector extension
CREATE SCHEMA IF NOT EXISTS extensions;
CREATE EXTENSION IF NOT EXISTS vector
WITH SCHEMA extensions;


-- 2. Conversations
CREATE TABLE public.conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);


-- 3. Messages
CREATE TABLE public.messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL
        REFERENCES public.conversations(id)
        ON DELETE CASCADE,
    role TEXT NOT NULL
        CONSTRAINT messages_role_check
        CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now()
);



-- 4. Long-term memories
CREATE TABLE public.memories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    key TEXT NOT NULL UNIQUE,
    value TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);


-- 5. RAG embeddings
CREATE TABLE public.message_embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    message_id UUID NOT NULL UNIQUE
        REFERENCES public.messages(id)
        ON DELETE CASCADE,
    embedding extensions.vector(1536) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now(),
    content TEXT
);


-- 6. RAG similarity search
CREATE OR REPLACE FUNCTION public.match_messages(
    query_embedding extensions.vector,
    match_count INTEGER DEFAULT 5
)
RETURNS TABLE (
    message_id UUID,
    content TEXT,
    similarity DOUBLE PRECISION
)
LANGUAGE sql
AS $$
    SELECT
        m.id AS message_id,
        e.content,
        1 - (
            e.embedding OPERATOR(extensions.<=>) query_embedding
        ) AS similarity
    FROM public.message_embeddings AS e
    JOIN public.messages AS m
        ON m.id = e.message_id
    WHERE e.content IS NOT NULL
      AND 1 - (
          e.embedding OPERATOR(extensions.<=>) query_embedding
      ) >= 0.50
    ORDER BY
        e.embedding OPERATOR(extensions.<=>) query_embedding
    LIMIT match_count;
$$;


-- 7. Enable Row Level Security
ALTER TABLE public.conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.memories ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.message_embeddings ENABLE ROW LEVEL SECURITY;
