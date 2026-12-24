import { createApi } from '@reduxjs/toolkit/query/react'
import { baseQuery } from './baseQuery'

export const collectionsApi = createApi({
  reducerPath: 'collectionsApi',
  baseQuery,
  tagTypes: ['Collection', 'Item'],
  endpoints: (builder) => ({
    // --- Коллекции ---
    getCollections: builder.query({
      query: () => '/collections',
      providesTags: ['Collection'],
    }),
    getCollection: builder.query({
      query: (id) => `/collections/${id}`,
      providesTags: (result, error, id) => [{ type: 'Collection', id }],
    }),
    createCollection: builder.mutation({
      query: (body) => ({
        url: '/collections',
        method: 'POST',
        body,
      }),
      invalidatesTags: ['Collection'],
    }),
    updateCollection: builder.mutation({
      query: ({ id, ...body }) => ({
        url: `/collections/${id}`,
        method: 'PATCH',
        body,
      }),
      invalidatesTags: (result, error, { id }) => [{ type: 'Collection', id }, 'Collection'],
    }),
    deleteCollection: builder.mutation({
      query: (id) => ({
        url: `/collections/${id}`,
        method: 'DELETE',
      }),
      // Вместе с коллекцией сервер удаляет её элементы.
      invalidatesTags: ['Collection', 'Item'],
    }),

    // --- Элементы ---
    getItems: builder.query({
      query: ({ collectionId, search, status, genre, sort } = {}) => {
        const params = new URLSearchParams()
        if (search) params.set('search', search)
        if (status) params.set('status', status)
        if (genre) params.set('genre', genre)
        if (sort) params.set('sort', sort)
        const qs = params.toString()
        return `/collections/${collectionId}/items${qs ? `?${qs}` : ''}`
      },
      providesTags: ['Item'],
    }),
    getItem: builder.query({
      query: (id) => `/items/${id}`,
      providesTags: ['Item'],
    }),
    createItem: builder.mutation({
      query: ({ collectionId, ...body }) => ({
        url: `/collections/${collectionId}/items`,
        method: 'POST',
        body,
      }),
      invalidatesTags: ['Item'],
    }),
    updateItem: builder.mutation({
      query: ({ id, ...body }) => ({
        url: `/items/${id}`,
        method: 'PATCH',
        body,
      }),
      invalidatesTags: ['Item'],
    }),
    deleteItem: builder.mutation({
      query: (id) => ({
        url: `/items/${id}`,
        method: 'DELETE',
      }),
      invalidatesTags: ['Item'],
    }),
  }),
})

export const {
  useGetCollectionsQuery,
  useGetCollectionQuery,
  useCreateCollectionMutation,
  useUpdateCollectionMutation,
  useDeleteCollectionMutation,
  useGetItemsQuery,
  useGetItemQuery,
  useCreateItemMutation,
  useUpdateItemMutation,
  useDeleteItemMutation,
} = collectionsApi
