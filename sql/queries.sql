-- Активные объявления в указанном районе: фильтрация, сортировка, страница.
SELECT l.id, a.name, l.kind, l.location
FROM listing AS l
JOIN animal AS a ON a.id = l.animal_id
WHERE l.status = 'open' AND l.location = :location
ORDER BY l.id DESC
LIMIT :limit OFFSET :offset;

-- Статистика по районам для активных объявлений.
SELECT location, COUNT(*) AS open_count
FROM listing
WHERE status = 'open'
GROUP BY location
HAVING COUNT(*) >= :minimum
ORDER BY open_count DESC, location;

-- Количество откликов. LEFT JOIN сохраняет объявления с нулём откликов.
SELECT l.id, a.name, COUNT(r.id) AS response_count
FROM listing AS l
JOIN animal AS a ON a.id = l.animal_id
LEFT JOIN response AS r ON r.listing_id = l.id
GROUP BY l.id, a.name
ORDER BY response_count DESC, l.id;

-- Поиск карточек определённого вида с параметром.
SELECT id, name, species FROM animal WHERE species = :species ORDER BY name, id;
