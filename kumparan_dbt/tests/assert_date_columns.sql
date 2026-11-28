/* 
This test is created to assert updated_at and deleted_at to be no less than created_at
*/

SELECT 
    article_id, 
    created_at,
    updated_at,
    deleted_at
FROM {{ref('stg_articles')}}
WHERE updated_at < created_at OR (deleted_at IS NOT NULL AND deleted_at < created_at)