{{
    config(
        materialized='incremental',
        unique_key='article_id',
        incremental_strategy='merge',
        cluster_by=['article_id'] 
    )
}}
-- partitioning will be useful when articles are queried more by date ranges, discussed with niti.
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
-- as discussed with faza and niti, this can be improved by injecting a time variable to avoid full scan & support partial backfill
-- proposed 2 new architecture: creating a pipeline run table to store latest timestamp + add another if condition that accepts value for backfill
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