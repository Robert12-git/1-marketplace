"""
This module represents the Producer.
Computer Systems Architecture Course
Assignment 1
March 2023
"""

from threading import Thread
import time

class Producer(Thread):
    """
    Class that represents a producer.
    """

    def __init__(self, products, marketplace, republish_wait_time, **kwargs):
        """
        Constructor.
        @type products: List()
        @param products: a list of products that the producer will produce
        @type marketplace: Marketplace
        @param marketplace: a reference to the marketplace
        @type republish_wait_time: Time
        @param republish_wait_time: the number of seconds that a producer must
        wait until the marketplace becomes available
        @type kwargs:
        @param kwargs: other arguments that are passed to the Thread's __init__()
        """
        Thread.__init__(self, **kwargs)
        self.products = products
        self.marketplace = marketplace
        self.republish_wait_time = republish_wait_time

    def run(self):
        while True:
            # Register the producer, generate id
            id_producer = self.marketplace.register_producer()
            for prod in self.products:
                product = prod[0]
                quantity = prod[1]
                wait_time = prod[2]
                for index in range(quantity):
                    if not self.marketplace.publish(id_producer, product):
                        time.sleep(self.republish_wait_time)
                        index -= 1
                    else:
                        time.sleep(wait_time)
