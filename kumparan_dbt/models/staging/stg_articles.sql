with standardized as (
    select
        _airbyte_raw_id,
        _airbyte_extracted_at,
        _airbyte_meta,
        _airbyte_generation_id,
        id as article_id,
        title as article_title,
        content as article_content,
        published_at,
        author_id,
        created_at,
        updated_at,
        deleted_at
    from {{source("kumparan","articles")}}
)

select 
    _airbyte_raw_id,
    _airbyte_extracted_at,
    _airbyte_meta,
    _airbyte_generation_id,
    article_id,
    author_id,
    article_title,
    article_content,
    published_at,
    created_at,
    updated_at,
    deleted_at
from standardized