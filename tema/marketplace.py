"""
This module represents the Marketplace.
Computer Systems Architecture Course
Assignment 1
March 2022
"""

from threading import Lock
import logging
import logging.handlers
import time

import unittest

class MarketPlaceTest(unittest.TestCase):
    """
    Unittesting for module marketplace
    """

    def setUp(self):
        """
        set queue size for marketplace
        """
        self.marketplace = Marketplace(20)
        self.products = [
            {
                "product_type": "Coffee",
                "name": "Indonezia",
                "acidity": 5.05,
                "roast_level": "MEDIUM",
                "price": 1
            },
            {
                "product_type": "Coffee",
                "name": "Brasil",
                "acidity": 5.09,
                "roast_level": "MEDIUM",
                "price": 7
            },
            {
                "product_type": "Tea",
                "name": "Wild Cherry",
                "type": "Black",
                "price": 5
            }
        ]

    def reset(self):
        """
        Reset market
        """
        self.marketplace = Marketplace(20)

    def test_register_producer(self):
        """
        Test if producer id's are properly generated
        """
        producer_id = self.marketplace.register_producer()
        self.assertTrue(producer_id != 0)
        second_producer_id = self.marketplace.register_producer()
        self.assertTrue(second_producer_id != 0 and
                        second_producer_id not in range(producer_id + 1))

    def test_publish(self):
        """
        Test if products are published properly
        """
        self.reset()
        list_producers = []
        for _ in range(3):
            list_producers.append(self.marketplace.register_producer())

        for producer_id in list_producers:
            for product in self.products:
                self.assertTrue(self.marketplace.publish(producer_id, product))

        list_producers_market = self.marketplace.producers_dictionary
        self.assertTrue(len(list_producers_market) == len(list_producers))
        for producer_id in list_producers_market:
            products = list_producers_market.get(producer_id)
            self.assertTrue(producer_id in list_producers)
            for product in products:
                self.assertTrue(product in self.products)

    def test_new_cart(self):
        '''
        Test creating a new cart in market
        '''
        cart_id = self.marketplace.new_cart()
        self.assertTrue(cart_id != 0)
        second_cart_id = self.marketplace.new_cart()
        self.assertTrue(second_cart_id != 0 and
                        second_cart_id not in range(cart_id + 1))

    def test_add_to_cart(self):
        '''
        Test adding product to cart
        '''
        self.reset()
        list_producers = []
        for _ in range(3):
            list_producers.append(self.marketplace.register_producer())

        for producer_id in list_producers:
            for product in self.products:
                self.marketplace.publish(producer_id, product)

        list_carts = []
        for _ in range(3):
            list_carts.append(self.marketplace.new_cart())

        for cart_id in list_carts:
            for product in self.products:
                self.assertTrue(self.marketplace.add_to_cart(cart_id, product))

        list_carts_market = self.marketplace.carts_dictionary
        self.assertTrue(len(list_carts_market) == len(list_carts))
        for cart_id in list_carts_market:
            cart_list = list_carts_market.get(cart_id)
            self.assertTrue(cart_id in list_carts)
            for product in cart_list:
                self.assertTrue(product[0] in self.products)

    def test_remove_from_cart(self):
        '''
        Test removing products from carts
        '''
        self.reset()
        list_producers = []
        for _ in range(3):
            list_producers.append(self.marketplace.register_producer())

        for producer_id in list_producers:
            for product in self.products:
                self.marketplace.publish(producer_id, product)

        list_carts = []
        for _ in range(3):
            list_carts.append(self.marketplace.new_cart())

        for cart_id in list_carts:
            for product in self.products:
                self.marketplace.add_to_cart(cart_id, product)

        for cart_id in list_carts:
            for product in self.products:
                self.marketplace.remove_from_cart(cart_id, product)

        list_carts_market = self.marketplace.carts_dictionary
        for cart_id in list_carts_market:
            products = list_carts_market.get(cart_id)
            self.assertTrue(len(products) == 0)

    def test_place_order(self):
        '''
        Test placing an order
        '''
        self.reset()
        list_producers = []
        for _ in range(3):
            list_producers.append(self.marketplace.register_producer())

        for producer_id in list_producers:
            for product in self.products:
                self.marketplace.publish(producer_id, product)

        list_carts = []
        for _ in range(3):
            list_carts.append(self.marketplace.new_cart())

        for cart_id in list_carts:
            for product in self.products:
                self.marketplace.add_to_cart(cart_id, product)

        for cart_id in list_carts:
            list_products_ordered = self.marketplace.place_order(cart_id)
            for product in list_products_ordered:
                self.assertTrue(product in self.products)

def get_prod_from_pair(pair_product):
    """
    Get only product, nor id  of producer which made product
    """
    return pair_product[0]

class Marketplace:
    """
    Class that represents the Marketplace. It's the central part of the implementation.
    The producers and consumers use its methods concurrently.
    """
    def __init__(self, queue_size_per_producer):
        """
        Constructor
        :type queue_size_per_producer: Int
        :param queue_size_per_producer: the maximum size of a queue associated with each producer
        """
        self.queue_size_per_producer = queue_size_per_producer
        self.id_producer = 0
        self.id_consumer = 0
        # Dictionary for the producers
        self.producers_dictionary = {}
        # Dictionary for the consumers carts
        self.carts_dictionary = {}
        # Lock used when add product in cart
        self.lock_add_cart = Lock()
        # Lock used when publish product in marketplace
        self.lock_publish = Lock()

        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s:%(levelname)s:%(message)s')
        formatter.converter = time.gmtime
        file_handler = logging.handlers.RotatingFileHandler('marketplace.log', backupCount = 5)
        file_handler.doRollover()
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)

    def register_producer(self):
        """
        register producer and generate id
        """
        self.id_producer = self.id_producer + 1
        self.producers_dictionary[self.id_producer] = []

        self.logger.info('New producer registered with id: %s\n', self.id_producer)

        return self.id_producer

    def publish(self, producer_id, product):
        """
        Adds the product provided by the producer to the marketplace
        :type producer_id: String
        :param producer_id: producer id
        :type product: Product
        :param product: the Product that will be published in the Marketplace
        :returns True or False. If the caller receives False, it should wait and then try again.
        """
        # Just a single producer can publish an product in a time
        with self.lock_publish:
            self.logger.info('Producer %s is tries to publish product:\n%s\n', producer_id, product)
            producers_list = self.producers_dictionary.get(producer_id)
            # Verify if the len for the producer queue
            if len(producers_list) >= self.queue_size_per_producer:
                return False

            self.producers_dictionary.get(producer_id).append(product)
            producers_list.append(product)
            self.producers_dictionary[producer_id] = producers_list
        # Free the lock for the producer id
        self.logger.info('Product:\n%s\npublished by producer %s\n', product, producer_id)
        return True

    def new_cart(self):
        """
        Creates a new cart for the consumer
        :returns an int representing the cart_id
        """
        self.id_consumer = self.id_consumer + 1
        self.carts_dictionary[self.id_consumer] = []

        return self.id_consumer

    def add_to_cart(self, cart_id, product):
        """
        Adds a product to the given cart. The method returns
        :type cart_id: Int
        :param cart_id: id cart
        :type product: Product
        :param product: the product to add to cart
        :returns True or False. If the caller receives False, it should wait and then try again
        """
        # Just a single consumer can add product in a time
        with self.lock_add_cart:
            # Iterate in list of list of producers
            id_producer_product = self.__get_id_producer(product)

            if id_producer_product == 0:
                return False

            # Remove product from producer with id
            producer_products = self.__get_list_products(id_producer_product)
            producer_products.remove(product)
            self.producers_dictionary[id_producer_product] = producer_products
            # Add product in cart
            cart_list = self.carts_dictionary.get(cart_id)
            cart_list.append([product, id_producer_product])
            self.carts_dictionary[cart_id] = cart_list

        return True

    def remove_from_cart(self, cart_id, product):
        """
        Removes a product from cart.
        :type cart_id: Int
        :param cart_id: id cart
        :type product: Product
        :param product: the product to remove from cart
        """
        # Take the list of products with id from carts dictionary
        find_id_prod = self.__find_product_in_cart(cart_id, product)
        if find_id_prod == 0:
            return
        # Remove product from cart
        self.carts_dictionary.get(cart_id).remove([product, find_id_prod])
        self.producers_dictionary.get(find_id_prod).append(product)

    def place_order(self, cart_id):
        """
        Return a list with all the products in the cart.
        :type cart_id: Int
        :param cart_id: id cart
        """
        # List with the product to order
        list_order = map (get_prod_from_pair, self.carts_dictionary.get(cart_id))
        self.carts_dictionary.pop(cart_id)

        return list_order

    def __get_id_producer(self, requested_prod):
        for producer_id in range(self.id_producer):
            for product in self.producers_dictionary.get(producer_id + 1):
                if requested_prod == product:
                    return producer_id + 1
        return 0

    def __find_product_in_cart(self, cart_id, requested_prod):
        for product, producer_id in self.carts_dictionary.get(cart_id):
            if product == requested_prod:
                return producer_id
        return 0

    def __get_list_products(self, producer_id):
        return self.producers_dictionary.get(producer_id)
