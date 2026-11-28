{{
    config(
        materialized='incremental',
        unique_key='article_id',
        incremental_strategy='merge'
    )
}}

with articles as (
    select
        article_id,
        author_id,
        article_title,
        article_content,
        published_at,
        created_at,
        updated_at,
        deleted_at
    from {{ref('stg_articles')}}

    {% if is_incremental() %}
        where updated_at >= (select max(updated_at) - interval '3 days' from {{this}})
            or  (deleted_at is not null and deleted_at >= (select max(deleted_at) - interval '3 days' from {{this}})) 
    {% endif %}
)

select
    article_id,
    author_id,
    article_title,
    article_content,
    published_at,
    created_at,
    updated_at,
    deleted_at
from articles