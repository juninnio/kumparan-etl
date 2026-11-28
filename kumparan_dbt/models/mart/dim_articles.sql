{{
    config(
        materialized='incremental',
        unique_key='article_id',
        incremental_strategy='merge',
        cluster_by=['article_id'] 
    )
}}
-- partitioning will be useful when articles are queried more by date ranges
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
        where updated_at >= timestamp_sub(
                coalesce((select max(updated_at) from {{ this }}), timestamp '1970-01-01'),
                interval 3 day
            )
           or (deleted_at is not null
               and deleted_at >= timestamp_sub(
                   coalesce((select max(deleted_at) from {{ this }}), timestamp '1970-01-01'),
                   interval 3 day
               ))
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