
import { useState } from "react";
import { useNavigate } from "react-router-dom";

import ProductForm from "../../components/ProductForm";
import { createProduct } from "../../services/api";
import { useAuth } from "../../context/useAuth";

function AddProduct() {
  const navigate = useNavigate();
  const { token } = useAuth();

  const [submitting, setSubmitting] = useState(false);
  const [serverError, setServerError] = useState("");

  async function handleCreateProduct(productData) {
    setSubmitting(true);
    setServerError("");

    try {
      await createProduct(productData, token);

      navigate("/products");
    } catch (error) {
      setServerError(error.message || "Failed to create product.");
      throw error;
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section className="page">
      <h1>Add Product</h1>

      <ProductForm
        onSubmit={handleCreateProduct}
        submitLabel="Add Product"
        submitting={submitting}
        serverError={serverError}
      />
    </section>
  );
}

export default AddProduct;

