from pyspark.sql import SparkSession, Window
from pyspark.sql.functions import col, count, dense_rank, row_number,sum,to_date,countDistinct


spark = SparkSession.builder.appName("PySpark").getOrCreate()
from pyspark.sql.functions import min, max
spark = SparkSession.builder.appName("PySpark").getOrCreate()
customers_df = spark.read \
    .option("header", True) \
    .option("inferSchema", True) \
    .csv("/workspaces/pyspark/datasets/customers.csv")
orders_df = spark.read \
    .option("header", True) \
    .option("inferSchema", True) \
    .csv("/workspaces/pyspark/datasets/orders.csv")

customer_window = Window.partitionBy("customer_id").orderBy("updated_at")
customers_df = customers_df.withColumn("row_number", row_number().over(customer_window))\
.filter(col("row_number") == 1)\
.drop("row_number")

order_window = Window.partitionBy("order_id").orderBy("updated_at")
orders_df = orders_df.withColumn("row_number", row_number().over(order_window))\
.filter(col("row_number") == 1)\
.drop("row_number")
revenue = orders_df.alias("o").join(customers_df.alias("c"),"customer_id")\
    .groupBy("country","customer_id","name")\
    .agg(sum("amount").alias("total_revenue"))
rank_window = Window.partitionBy("country").orderBy(col("total_revenue").desc())
result_df = revenue.withColumn("rank",\
                               dense_rank().over(rank_window)).filter(col("rank") <= 3)
result_df.show()
