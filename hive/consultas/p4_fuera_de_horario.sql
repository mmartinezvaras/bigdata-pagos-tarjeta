-- EXTRA · ¿Qué pagos en persona se hicieron con el comercio cerrado? (alerta para fraude)
-- Son datos válidos, por eso no van a cuarentena, pero alguien debería revisarlos.
-- Horas de Madrid. TRANSPORTE no sale nunca porque cobra a cualquier hora.
SELECT tx_id,
       card_id,
       fecha,
       hora_madrid         AS hora,
       merchant_id,
       merchant_category   AS categoria,
       importe
FROM pagos.pagos_limpios
WHERE channel = 'FISICO'
  AND (   (merchant_category IN ('ALIMENTACION', 'SALUD') AND (hora_madrid < 9  OR hora_madrid >= 22))
       OR (merchant_category IN ('ELECTRONICA', 'MODA')   AND (hora_madrid < 10 OR hora_madrid >= 22))
       OR (merchant_category = 'VIAJES'                   AND (hora_madrid < 8  OR hora_madrid >= 23))
       OR (merchant_category = 'RESTAURACION'             AND hora_madrid >= 2 AND hora_madrid < 7)
       OR (merchant_category = 'OCIO'                     AND hora_madrid >= 2 AND hora_madrid < 10))
ORDER BY fecha, hora, tx_id;
