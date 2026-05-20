import json, logging, random
import numpy as np
from typing import List, Dict

logger = logging.getLogger(__name__)

INTERACTION_KEY = "cf:interactions"   # Redis hash: user_id -> JSON list of product_ids
MODEL_KEY       = "cf:model"          # Redis key for persisted model state


class CollaborativeFilter:
    """
    User-based Collaborative Filtering using Matrix Factorization (SVD).

    The interaction matrix M[user_idx][product_idx] = rating (implicit: 1.0 for purchase).
    Recommendations are computed as: M_approx = U @ Sigma @ Vt (truncated SVD).
    'Users who bought X also bought Y' logic emerges from the factorization.
    """

    def __init__(self, redis_client, n_factors: int = 20):
        self.redis      = redis_client
        self.n_factors  = n_factors
        self.user_index:    Dict[str, int] = {}
        self.product_index: Dict[str, int] = {}
        self.matrix:    np.ndarray = np.zeros((0, 0))
        self.U = self.Sigma = self.Vt = None
        self._is_trained = False

    async def load_or_train(self):
        """Load existing interactions from Redis and train the model."""
        try:
            interactions = await self.redis.hgetall(INTERACTION_KEY)
            if interactions:
                await self._build_matrix(interactions)
                if self.matrix.shape[0] > 1 and self.matrix.shape[1] > 1:
                    self._train_svd()
                    logger.info(f"CF model trained: {self.matrix.shape[0]} users, {self.matrix.shape[1]} products")
                else:
                    self._seed_demo_data()
            else:
                self._seed_demo_data()
        except Exception as e:
            logger.error(f"CF model load error: {e}")
            self._seed_demo_data()

    def _seed_demo_data(self):
        """Seed synthetic interaction data so recommendations work immediately on startup."""
        logger.info("Seeding synthetic CF interaction data...")
        n_users, n_products = 100, 500
        self.user_index    = {f"user_{i}":    i for i in range(n_users)}
        self.product_index = {f"product_{i}": i for i in range(n_products)}
        # Sparse random interaction matrix (2% density)
        self.matrix = (np.random.rand(n_users, n_products) > 0.98).astype(float)
        self._train_svd()
        self._is_trained = True

    async def _build_matrix(self, interactions: dict):
        all_products = set()
        user_products = {}
        for user_id, products_json in interactions.items():
            products = json.loads(products_json)
            user_products[user_id] = products
            all_products.update(products)

        self.user_index    = {u: i for i, u in enumerate(user_products.keys())}
        self.product_index = {p: i for i, p in enumerate(all_products)}

        n_users    = len(self.user_index)
        n_products = len(self.product_index)
        self.matrix = np.zeros((n_users, n_products))

        for user_id, products in user_products.items():
            u_idx = self.user_index[user_id]
            for p in products:
                if p in self.product_index:
                    self.matrix[u_idx][self.product_index[p]] = 1.0

    def _train_svd(self):
        """Truncated SVD (Matrix Factorization for collaborative filtering)."""
        try:
            from numpy.linalg import svd
            k = min(self.n_factors, min(self.matrix.shape) - 1)
            if k < 1:
                return
            U, s, Vt = svd(self.matrix, full_matrices=False)
            self.U     = U[:, :k]
            self.Sigma = np.diag(s[:k])
            self.Vt    = Vt[:k, :]
            self._is_trained = True
            logger.info(f"SVD trained with k={k} factors")
        except Exception as e:
            logger.error(f"SVD training failed: {e}")

    async def record_purchase(self, user_id: str, product_ids: List[str]):
        """Update interaction matrix when ORDER_CREATED event arrives."""
        existing_json = await self.redis.hget(INTERACTION_KEY, user_id)
        existing = json.loads(existing_json) if existing_json else []
        existing = list(set(existing + product_ids))
        await self.redis.hset(INTERACTION_KEY, user_id, json.dumps(existing))
        # Retrain periodically (every 50 new interactions)
        count = await self.redis.hincrby("cf:interaction_count", "total", len(product_ids))
        if count % 50 == 0:
            await self.load_or_train()

    def get_recommendations(self, user_id: str, n: int = 10) -> List[str]:
        """
        Return top-N product IDs recommended for a user.
        Falls back to popularity-based if user is cold-start.
        """
        if not self._is_trained:
            return self._cold_start(n)

        if user_id in self.user_index and self.U is not None:
            u_idx   = self.user_index[user_id]
            scores  = self.U[u_idx] @ self.Sigma @ self.Vt
            # Exclude already-purchased items
            already = np.where(self.matrix[u_idx] > 0)[0]
            scores[already] = -np.inf
            top_indices = np.argsort(scores)[::-1][:n]
            reverse_map = {v: k for k, v in self.product_index.items()}
            return [reverse_map[i] for i in top_indices if i in reverse_map]

        return self._cold_start(n)

    def _cold_start(self, n: int) -> List[str]:
        """Return most popular products (highest column sums) for new users."""
        if self.matrix.size == 0:
            return []
        popularity = self.matrix.sum(axis=0)
        top_indices = np.argsort(popularity)[::-1][:n]
        reverse_map = {v: k for k, v in self.product_index.items()}
        return [reverse_map[i] for i in top_indices if i in reverse_map]

    def get_similar_products(self, product_id: str, n: int = 10) -> List[str]:
        """'Users who bought X also bought Y' — item-item similarity via Vt rows."""
        if not self._is_trained or self.Vt is None:
            return []
        if product_id not in self.product_index:
            return self._cold_start(n)

        p_idx   = self.product_index[product_id]
        p_vec   = self.Vt[:, p_idx]
        scores  = self.Vt.T @ p_vec
        scores[p_idx] = -np.inf
        top_indices = np.argsort(scores)[::-1][:n]
        reverse_map = {v: k for k, v in self.product_index.items()}
        return [reverse_map[i] for i in top_indices if i in reverse_map]
