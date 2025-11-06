import sys
from operator import add

from pyspark import SparkConf, SparkContext
from pyspark.streaming import StreamingContext

def aggregate_count(new_values, total_sum):
    return sum(new_values) + (total_sum or 0)


# create spark configuration
conf = SparkConf()
conf.setAppName("WordCount")

# create spark context with the above configuration
sc = SparkContext(conf=conf)

# sc.setLogLevel("INFO")
# sc.setLogLevel("ERROR")
sc.setLogLevel("FATAL")


# create the Streaming Context from the above spark context with interval size 2 seconds
ssc = StreamingContext(sc, 5)


# setting a checkpoint to allow RDD recovery
ssc.checkpoint("checkpoint_WordCount_App")

# read data from port 9009
dataStream = ssc.socketTextStream("localhost", 9009)

stream = dataStream.window(180, 5)

# Task 2: Which Airline has the most of the cancelation of flights in the last 3 minutes? Update it every 5 second and print the last 10 values. 
cancelled_airlines = stream.map(lambda line: (line.split(',')[4], int(line.split(',')[24])))

cancelled_count = cancelled_airlines.reduceByKey(lambda x, y: x + y).transform(lambda rdd: rdd.sortBy(lambda x: x[1], ascending=False))

print("--- Task 2 ---")
cancelled_count.pprint(10)

# start the streaming computation
ssc.start()

# wait for the streaming to finish
ssc.awaitTermination()


