<template>
  <div>
    <h1>{{ message }}</h1>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: "HelloWorld",
  data() {
    return {
      message: "Loading...",
    };
  },
  mounted() {
    axios.get("http://127.0.0.1:8000/api/hello/")
      .then(response => {
        this.message = response.data.message;
      });
  }
};
</script>
