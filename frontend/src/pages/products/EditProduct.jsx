
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import LoadingState from "../../components/LoadingState";
import ErrorMessage from "../../components/ErrorMessage";
import ProductForm from "../../components/ProductForm";
import { getProductById, updateProduct } from "../../services/api";
import { useAuth } from "../../context/useAuth";

function EditProduct() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { token } = useAuth();

  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    async function fetchProduct() {
      try {
        setLoading(true);
        setError("");

        const data = await getProductById(id, token);
        setProduct(data);
      } catch (err) {
        setError(err.message || "Failed to load product.");
      } finally {
        setLoading(false);
      }
    }

    if (token) {
      fetchProduct();
    }
  }, [id, token]);

  async function handleUpdateProduct(productData) {
    setSubmitting(true);
    setError("");

    try {
      await updateProduct(id, productData, token);
      navigate("/products");
    } catch (err) {
      setError(err.message || "Failed to update product.");
      throw err;
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return <LoadingState message="Loading product..." />;
  }

  if (error && !product) {
    return (
      <section className="page">
        <h1>Edit Product</h1>
        <ErrorMessage message={error} />
      </section>
    );
  }

  if (!product) {
    return <section className="page">Product not found.</section>;
  }

  return (
    <section className="page">
      <h1>Edit Product</h1>

      <ProductForm
        key={product.id}
        initialValues={product}
        onSubmit={handleUpdateProduct}
        submitLabel="Save Changes"
        submitting={submitting}
        serverError={error}
      />
    </section>
  );
}

export default EditProduct;

